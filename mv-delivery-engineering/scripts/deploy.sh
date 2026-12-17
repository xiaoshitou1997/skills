#!/usr/bin/env bash
# Deploy prebuilt immutable images and manage promotion/rollback (delivery side of the pipeline).
# 所有部署目标一律经 SSH 访问;宿主不安装 Docker,不直接操作容器。
# 镜像由 image-build.sh 在构建点产出;本脚本只做预检、分发、启动、健康验证、收据与回滚。
# 目标机不执行构建,只加载并运行不可变镜像;镜像常驻,任何流程不得 rmi/prune/清理镜像。
set -euo pipefail
umask 077

HERE=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
SKILL_ROOT=$(dirname "$HERE")
# 宿主收据目录状态落在本机,路径常量按仓库约定提供环境变量覆盖。
MV_DELIVERY_STANDARDS_HOME=${MV_DELIVERY_STANDARDS_HOME:-$HOME/.mv/delivery-engineering}
ACTION=${1:-}
ENV=${2:-}
APP=${3:-}
IMAGE=${4:-}
APPROVAL=${5:-}

usage() {
  echo 'Usage: deploy.sh deploy dev|prod APP IMAGE [--approve-prod]' >&2
  echo '       deploy.sh status dev|prod APP' >&2
  echo '       deploy.sh rollback dev|prod APP [--approve-prod] [--service NAME]' >&2
  exit 2
}

[[ "$ACTION" =~ ^(deploy|status|rollback)$ ]] || usage
[[ "$ENV" =~ ^(dev|prod)$ ]] || usage
[[ "$APP" =~ ^[a-z][a-z0-9_-]{0,62}$ ]] || { echo 'APP must be lowercase letters/digits/hyphens/underscores' >&2; exit 2; }
SERVICE=''
if [[ "$ACTION" == deploy ]]; then
  [[ "$IMAGE" =~ ^[a-zA-Z0-9][a-zA-Z0-9._:/@-]{0,199}$ ]] || { echo 'Unsafe or empty image ref' >&2; exit 2; }
fi
if [[ "$ACTION" == rollback ]]; then
  shift 3
  while (($#)); do
    case "$1" in
      --approve-prod) APPROVAL=--approve-prod ;;
      --service)
        shift
        SERVICE=${1:-}
        [[ -n "$SERVICE" ]] || { echo '--service requires a service name' >&2; exit 2; }
        ;;
      *) echo "Unknown rollback argument: $1" >&2; exit 2 ;;
    esac
    shift
  done
fi
# Fail closed before SSH, SCP, or local receipt creation.
echo 'Deployment, rollback and status are unavailable pending safety verification' >&2
exit 3
if [[ "$ENV" == prod && "$ACTION" != status ]]; then
  [[ "$APPROVAL" == --approve-prod ]] || { echo 'Production mutation requires --approve-prod after explicit user authorization' >&2; exit 3; }
fi

if [[ "$ACTION" == deploy && "$ENV" == prod && ! "${FF_REQUIRE_DEV_PROOF:-1}" =~ ^[01]$ ]]; then
  echo 'FF_REQUIRE_DEV_PROOF must be 0 or 1' >&2; exit 2
fi

# Health URL/timeout follow the target runner input contract.
if [[ -n "${FF_HEALTH_URL:-}" && ! "${FF_HEALTH_URL}" =~ ^https?://[a-zA-Z0-9._:/-]+$ ]]; then
  echo 'FF_HEALTH_URL contains unsupported characters; use a simple http(s) health URL without query/credentials' >&2
  exit 2
fi
if [[ -n "${FF_READY_TIMEOUT:-}" && ! "${FF_READY_TIMEOUT}" =~ ^[0-9]+$ ]]; then
  echo 'FF_READY_TIMEOUT must be a positive integer (seconds)' >&2
  exit 2
fi
if [[ "$ACTION" == deploy && "$ENV" == prod && "$IMAGE" == *-dirty* ]]; then
  echo 'Refusing to deploy an image tagged from an uncommitted working tree to prod' >&2
  exit 3
fi

# 部署目标一律经 SSH:dev 与 prod 各自必填,无本机缺省目标,不设宿主侧容器通道。
if [[ "$ENV" == prod ]]; then
  SSH_DEST=${FF_PROD_SSH:-}
  SSH_KEY=${FF_PROD_SSH_KEY:-}
  [[ -n "$SSH_DEST" ]] || { echo 'FF_PROD_SSH must be set' >&2; exit 3; }
  if [[ "$SSH_DEST" == "${FF_DEV_SSH:-}" ]]; then
    echo 'Dev and prod cannot use the same SSH target and app directory' >&2; exit 3
  fi
else
  SSH_DEST=${FF_DEV_SSH:-}
  SSH_KEY=${FF_DEV_SSH_KEY:-}
  [[ -n "$SSH_DEST" ]] || { echo 'FF_DEV_SSH must be set' >&2; exit 3; }
fi
# Explicitly constrain identity syntax; SSH will validate host keys with user's configured known_hosts.
if [[ ! "$SSH_DEST" =~ ^[a-zA-Z0-9_.-]+@[a-zA-Z0-9_.-]+$ ]]; then
  echo 'SSH destination must look like user@host (use ~/.ssh/config for custom ports)' >&2
  exit 2
fi
SSH_OPTS=(-o BatchMode=yes)
SCP_OPTS=(-o BatchMode=yes)
if [[ -n "$SSH_KEY" ]]; then SSH_OPTS+=(-i "$SSH_KEY"); SCP_OPTS+=(-i "$SSH_KEY"); fi

# Tag 在发布时生成:<项目版本>-<git sha 前12位>[-dirty]-<UTC yyyyMMddHHMMSS>。
# hash 锚发布时工作区 HEAD(发版基准点);非 Git 目录记 unversioned 且强制 -dirty,与镜像 Tag 同纪律。
VERSION=''
if [[ "$ACTION" == deploy ]]; then
  GIT_SHA=$(git rev-parse --short=12 HEAD 2>/dev/null || echo unversioned)
  if [[ "$GIT_SHA" == unversioned || -n "$(git status --porcelain 2>/dev/null)" ]]; then DIRTY=-dirty; else DIRTY=''; fi
  VERSION="version_$(date -u +%Y%m%d%H%M%S)_${GIT_SHA}${DIRTY}"
  if [[ "$ENV" == prod && "$DIRTY" == -dirty ]]; then
    echo 'Refusing to deploy an uncommitted working tree version to prod' >&2
    exit 3
  fi
fi

project_checks() {
  [[ -f .dockerignore ]] || { echo 'Missing .dockerignore; refuse sending unsanitized Docker build context' >&2; exit 3; }
  # This is a minimum guard; negative patterns and other secrets still need human review.
  grep -Eq '^\.env\*([[:space:]]|$)' .dockerignore || { echo '.dockerignore must contain .env*' >&2; exit 3; }
  grep -Eq '^\.git([[:space:]]|$)' .dockerignore || { echo '.dockerignore must contain .git' >&2; exit 3; }
  if grep -Eq '^![[:space:]]*\.env' .dockerignore; then
    echo 'Dangerous negated env ignore rule' >&2; exit 3
  fi
}

env_checks() {
  local path=".env.$ENV"
  [[ -f "$path" ]] || { echo "Missing $path" >&2; exit 3; }
  if command -v git >/dev/null 2>&1 && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if git ls-files --error-unmatch "$path" >/dev/null 2>&1; then echo "$path is tracked by git; refuse deploy" >&2; exit 3; fi
  fi
  if ! grep -Eq "^APP_ENV=$ENV\r?$" "$path"; then echo "$path must set APP_ENV=$ENV" >&2; exit 3; fi
}

# SSH 把 argv 重新拼成远端 shell 命令;逐参数 POSIX 单引号编码,保留空参数。
# 不用 printf %q:远端登录 shell 不保证是 Bash。
ssh_cli() {
  local remote_command='' arg
  for arg in "$@"; do
    arg=${arg//\'/\'\\\'\'}
    remote_command+=" '$arg'"
  done
  ssh "${SSH_OPTS[@]}" "$SSH_DEST" "$remote_command"
}

receipt_valid() {
  local file=$1 image_id=$2
  [[ -f "$file" && "$(<"$file")" == "$(printf 'mv-delivery-engineering-receipt-v3	%s' "$image_id")" ]]
}

case "$ACTION" in
  deploy)
    project_checks
    env_checks
    bash "$SKILL_ROOT/scripts/deploy-preflight.sh" "$ENV" "$APP"
    # 主镜像先行分发:目标机已有该镜像直接使用,缺失时经镜像仓库拉取;不构建,不从宿主直传镜像数据。
    if ! ssh_cli docker image inspect "$IMAGE" >/dev/null 2>&1; then
      echo "Image absent on target; pulling from registry: $IMAGE" >&2
      ssh_cli docker pull "$IMAGE" >/dev/null
    fi
    TARGET_ID=$(ssh_cli docker image inspect --format '{{.Id}}' "$IMAGE") || { echo "Image unavailable on target: $IMAGE" >&2; exit 3; }
    [[ "$TARGET_ID" =~ ^sha256:[0-9a-f]{64}$ ]] || { echo 'Target returned unexpected image ID' >&2; exit 3; }
    if [[ "$ENV" == prod && "${FF_REQUIRE_DEV_PROOF:-1}" == 1 ]]; then
      # 晋级门禁第一段(本机,上传前):主镜像按目标机 Image ID 核对本机 dev 收据。
      RECEIPT_FILE="$MV_DELIVERY_STANDARDS_HOME/receipts/$APP/v3/${TARGET_ID//:/-}"
      receipt_valid "$RECEIPT_FILE" "$TARGET_ID" || { echo 'Image has no verified dev deployment receipt; deploy to dev first (or explicitly set FF_REQUIRE_DEV_PROOF=0 after risk review)' >&2; exit 3; }
    fi
    COMPOSE=${FF_COMPOSE_FILE:-}
    if [[ -z "$COMPOSE" ]]; then
      if [[ -f compose.delivery.yml ]]; then COMPOSE=compose.delivery.yml; else COMPOSE="$SKILL_ROOT/templates/compose.delivery.yml"; fi
    fi
    [[ -f "$COMPOSE" ]] || { echo "Missing Compose file: $COMPOSE" >&2; exit 3; }
    ssh "${SSH_OPTS[@]}" "$SSH_DEST" "mkdir -p '.mv/delivery-engineering/$APP' && chmod 700 '.mv/delivery-engineering/$APP'"
    scp "${SCP_OPTS[@]}" "$COMPOSE" "$SSH_DEST:.mv/delivery-engineering/$APP/compose.yml" >/dev/null
    scp "${SCP_OPTS[@]}" ".env.$ENV" "$SSH_DEST:.mv/delivery-engineering/$APP/.env.$ENV" >/dev/null
    # scp 落盘到 target-runner 收紧权限之间有窗口,立即按 600 收口。
    ssh "${SSH_OPTS[@]}" "$SSH_DEST" "chmod 600 '.mv/delivery-engineering/$APP/.env.$ENV'"
    if [[ "$ENV" == prod && "${FF_REQUIRE_DEV_PROOF:-1}" == 1 ]]; then
      # 晋级门禁第二段(本机,启动前):plan 取目标机完整镜像清单,逐镜像核对收据并拒绝 -dirty。
      PLAN_OUTPUT=$(ssh_cli bash -s -- plan "$ENV" "$APP" "$IMAGE" "${FF_HEALTH_URL:-}" "${FF_READY_TIMEOUT:-}" '' '' < "$HERE/target-runner.sh")
      while IFS= read -r gate_line; do
        case "$gate_line" in
          PLAN_LINE=*)
            gate_row=${gate_line#PLAN_LINE=}
            gate_img=$(printf '%s\n' "$gate_row" | cut -f1)
            gate_id=$(printf '%s\n' "$gate_row" | cut -f2)
            if [[ "$gate_img" == *-dirty* ]]; then
              echo "Refusing to deploy an image tagged from an uncommitted working tree to prod: $gate_img" >&2
              exit 3
            fi
            gate_receipt="$MV_DELIVERY_STANDARDS_HOME/receipts/$APP/v3/${gate_id//:/-}"
            receipt_valid "$gate_receipt" "$gate_id" || { echo "Image has no verified dev deployment receipt: $gate_img" >&2; exit 3; }
            ;;
        esac
      done <<< "$PLAN_OUTPUT"
    fi
    OUTPUT=$(ssh_cli bash -s -- deploy "$ENV" "$APP" "$IMAGE" "${FF_HEALTH_URL:-}" "${FF_READY_TIMEOUT:-}" "$VERSION" "$SERVICE" < "$HERE/target-runner.sh")
    printf '%s\n' "$OUTPUT"
    if [[ "$ENV" == dev && "$OUTPUT" == *"VERIFIED_HEALTH=strong"* ]]; then
      # 版本级 dev 收据:清单里每个 Image ID 一条,晋级门禁按它逐镜像核对。
      # 文件名不沿用 Image ID 原文:sha256:xxx 的冒号在 Windows 是 NTFS 备用数据流语义,统一替换为连字符。
      RECEIPT_DIR="$MV_DELIVERY_STANDARDS_HOME/receipts/$APP/v3"
      mkdir -p "$RECEIPT_DIR"
      chmod 700 "$RECEIPT_DIR"
      printf '%s\n' "$OUTPUT" | while IFS= read -r receipt_line; do
        case "$receipt_line" in
          MANIFEST_LINE=*)
            receipt_row=${receipt_line#MANIFEST_LINE=}
            receipt_img=$(printf '%s\n' "$receipt_row" | cut -f2)
            receipt_id=$(printf '%s\n' "$receipt_row" | cut -f3)
            printf 'mv-delivery-engineering-receipt-v3\t%s\n' "$receipt_id" > "$RECEIPT_DIR/${receipt_id//:/-}"
            chmod 600 "$RECEIPT_DIR/${receipt_id//:/-}"
            ;;
        esac
      done
      echo "DEV_RECEIPT=$VERSION"
    elif [[ "$ENV" == dev ]]; then
      echo 'No promotable dev receipt: verify single-service readiness and configured container health, then redeploy' >&2
    fi
    ;;
  status|rollback)
    ssh_cli bash -s -- "$ACTION" "$ENV" "$APP" '' "${FF_HEALTH_URL:-}" "${FF_READY_TIMEOUT:-}" '' "$SERVICE" < "$HERE/target-runner.sh"
    ;;
esac
