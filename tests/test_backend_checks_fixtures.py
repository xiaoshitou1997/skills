"""backend-checks 判据夹具回归：本次 P1-A 修订判据的正例+反例逐项验证（命中计数断言）。

夹具经 bash 落盘（DLP 透明加密环境：python 写出对子进程只呈现密文，bash 写出全链明文，
与 test_workflows 的 _bash_write 同纪律）；每场景断言期望判据码在场/缺席与具体键命中。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which('bash') or 'bash'
BC = ROOT / 'mv-backend-engineering/scripts/backend-checks'
DL = ROOT / 'mv-delivery-engineering/scripts'


def bash_write(path, content):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([BASH, '-c', 'printf %s "$W" > "$P"', 'fixture-write'],
                   env={**os.environ, 'W': content, 'P': str(path)},
                   check=True, capture_output=True)


def run_check(script, root, props=None):
    """运行机检脚本返回 (exit_code, 输出)。props={路径后缀: 文本} 经 load() 接缝供给——
    .properties 在 TSD 环境落盘即封密（读时按文件名模式过滤，子链进程恒读密文），
    属性夹具内容由测试常量直供同一接缝，判定代码路径不受影响；CI 无 TSD 时行为一致。"""
    import contextlib
    import importlib.util
    import io
    spec = importlib.util.spec_from_file_location('fixture_check_%s' % Path(script).stem, script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    props = {k.replace('\\', '/'): v for k, v in (props or {}).items()}
    if hasattr(mod, 'load') and props:
        orig_load = mod.load

        def load(p):
            key = str(p).replace(os.sep, '/')
            for suffix, content in props.items():
                if key.endswith(suffix):
                    return content
            return orig_load(p)

        mod.load = load
    buf = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(buf):
        try:
            sys.argv = [str(script), str(root)]
            mod.main()
        except SystemExit as e:
            code = e.code or 0
    return code, buf.getvalue()


def codes(output):
    return set(re.findall(r'\[([A-Z]+\d+)\]', output))


def import_manifest():
    import importlib.util
    spec = importlib.util.spec_from_file_location('check_skeleton_fixture', BC / 'check_skeleton.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.COMMON_MANIFEST


def build_common(directory, manifest, drop=(), extra=()):
    """按清单生成 -common 固定件最小字面（实体类带 @Entity/@Table，其余空类）。"""
    for pkg, classes in manifest.items():
        for cls in classes:
            if cls in drop:
                continue
            if cls.endswith('Entity'):
                body = ('import jakarta.persistence.Entity;\nimport jakarta.persistence.Table;\n\n'
                        '@Entity\n@Table(name = "%s")\npublic class %s {\n}\n' % (cls.lower(), cls))
            else:
                body = 'public class %s {\n}\n' % cls
            bash_write(Path(directory) / pkg / (cls + '.java'), body)
        if pkg == 'i18n':
            for cls in extra:
                bash_write(Path(directory) / pkg / (cls + '.java'), 'public class %s {\n}\n' % cls)


LOCALE_KEYS_JAVA = (
    'public class LocaleKeys {\n'
    '    static String baseKey(String b) { return b; }\n'
    '    String k1 = baseKey("dict.order-status.pending.label");\n'
    '    String k2 = baseKey("common.success.message");\n'
    '    String k3 = baseKey("dict.pay.channel.desc");\n'
    '    String k4 = baseKey("dict.pay.channel.hint");\n'
    '    String k5 = baseKey("dict.legacy.title");\n'
    '}\n'
)


class BackendCheckFixtureTests(unittest.TestCase):
    maxDiff = None

    def test_structure_f3_f9(self):
        with tempfile.TemporaryDirectory() as d:
            java = Path(d, 'shop-service/src/main/java/com/shop')
            bash_write(java / 'entity/UserEntity.java',
                       'import jakarta.persistence.Entity;\nimport jakarta.persistence.Table;\n\n'
                       '@Entity\n@Table(name = "users")\npublic class UserEntity {\n}\n')
            bash_write(java / 'entity/NoTableEntity.java',
                       'import jakarta.persistence.Entity;\n\n'
                       '@Entity\npublic class NoTableEntity {\n}\n')
            bash_write(java / 'controller/LooseEntity.java',
                       'import jakarta.persistence.Entity;\n\n@Entity\npublic class LooseEntity {\n}\n')
            bash_write(java / 'service/OrderService.java', 'public class OrderService {\n}\n')
            bash_write(java / 'service/BadRepo.java', 'public class BadRepo {\n}\n')
            common = Path(d, 'shop-common/src/main/java/com/shop/common')
            build_common(common, import_manifest())
            bash_write(common / 'otp/OtpEntity.java',
                       'import jakarta.persistence.Entity;\nimport jakarta.persistence.Table;\n\n'
                       '@Entity\n@Table(name = "otp_codes")\npublic class OtpEntity {\n}\n')
            code, out = run_check(BC / 'check_structure.py', d)
            cs = codes(out)
            self.assertIn('F9', cs, out)                       # service/BadRepo 反例命中
            self.assertIn('BadRepo', out)
            self.assertIn('F3', cs, out)                       # controller 域实体落位反例命中
            self.assertIn('LooseEntity', out)
            self.assertIn('NoTableEntity', out)                # entity 域缺 @Table 反例命中
            self.assertIn('未显式声明 @Table 表名', out)
            self.assertNotIn('UserEntity', out)                # entity/ 正例不误伤
            self.assertNotIn('OtpEntity 落在', out)             # -common 机制实体落位豁免正例
            self.assertEqual(code, 1)

    def test_annotations_g24(self):
        with tempfile.TemporaryDirectory() as d:
            java = Path(d, 'shop-service/src/main/java/com/shop')
            bash_write(java / 'service/OrderService.java',
                       'import jakarta.persistence.EntityManager;\n\n'
                       'public class OrderService {\n    private final EntityManager entityManager;\n}\n')
            bash_write(java / 'repository/OrderRepositoryImpl.java',
                       'import jakarta.persistence.EntityManager;\n\n'
                       'public class OrderRepositoryImpl {\n    private final EntityManager entityManager;\n}\n')
            code, out = run_check(BC / 'check_annotations.py', d)
            self.assertIn('G24', codes(out), out)              # Service 域 EntityManager 反例命中
            self.assertIn('OrderService', out)
            self.assertNotIn('OrderRepositoryImpl', out)       # repository 域正例不误伤
            self.assertEqual(code, 1)

    def test_annotations_g37_boundary_metrics(self):
        with tempfile.TemporaryDirectory() as d:
            java = Path(d, 'shop-service/src/main/java/com/shop')
            bash_write(java / 'service/PayService.java',
                       'import io.micrometer.core.instrument.MeterRegistry;\n\n'
                       'public class PayService {\n    private final MeterRegistry meterRegistry;\n}\n')
            bash_write(java / 'service/OrderService.java',
                       'public class OrderService {\n'
                       '    private final BoundaryMetrics boundaryMetrics;\n}\n')
            bash_write(Path(d, 'shop-common/src/main/java/com/shop/common/boundary/BoundaryMetrics.java'),
                       'import io.micrometer.core.instrument.MeterRegistry;\n\n'
                       'public class BoundaryMetrics {\n}\n')
            code, out = run_check(BC / 'check_annotations.py', d)
            self.assertIn('G37', codes(out), out)              # 业务模块直用 Micrometer 反例命中
            self.assertIn('PayService', out)
            self.assertIn('io.micrometer', out)
            self.assertNotIn('common/boundary', out)           # boundary 机制件豁免正例（路径不出现）
            self.assertNotIn('OrderService', out)              # 经 BoundaryMetrics 承载正例不误伤
            self.assertEqual(code, 1)

    def test_resources_r7_word_set(self):
        with tempfile.TemporaryDirectory() as d:
            res = Path(d, 'shop-service/src/main/resources')
            keys = ['dict.order-status.pending.label', 'common.success.message',
                    'dict.pay.channel.desc', 'dict.pay.channel.hint', 'dict.legacy.title']
            body = ''.join('%s=%s\n' % (k, k) for k in keys)
            for name in ('messages_zh_CN.properties', 'messages_en_US.properties'):
                bash_write(res / name, body)               # 落盘留档；判定内容由 props 直供（TSD 封密不依赖）
            bash_write(Path(d, 'shop-service/src/main/java/com/shop/i18n/LocaleKeys.java'),
                       LOCALE_KEYS_JAVA)
            props = {'shop-service/src/main/resources/messages_zh_CN.properties': body,
                     'shop-service/src/main/resources/messages_en_US.properties': body}
            code, out = run_check(BC / 'check_resources.py', d, props)
            self.assertIn('R7', codes(out), out)               # 词表外尾段 title 反例命中
            self.assertIn('dict.legacy.title', out)
            for key in ('dict.order-status.pending.label', 'common.success.message',
                        'dict.pay.channel.desc', 'dict.pay.channel.hint'):
                self.assertNotIn(key, out)                     # 闭集内四词正例不误伤
            self.assertNotIn('R5', codes(out), out)
            self.assertNotIn('R8', codes(out), out)
            self.assertEqual(code, 1)

    def test_resources_r5_parity(self):
        with tempfile.TemporaryDirectory() as d:
            res = Path(d, 'shop-service/src/main/resources')
            zh = 'common.success.message=ok\ndict.pay.extra.label=extra\n'
            en = 'common.success.message=ok\n'
            bash_write(res / 'messages_zh_CN.properties', zh)
            bash_write(res / 'messages_en_US.properties', en)
            bash_write(Path(d, 'shop-service/src/main/java/com/shop/i18n/LocaleKeys.java'),
                       'public class LocaleKeys {\n'
                       '    static String baseKey(String b) { return b; }\n'
                       '    String k2 = baseKey("common.success.message");\n'
                       '    String k6 = baseKey("dict.pay.extra.label");\n}\n')
            props = {'shop-service/src/main/resources/messages_zh_CN.properties': zh,
                     'shop-service/src/main/resources/messages_en_US.properties': en}
            code, out = run_check(BC / 'check_resources.py', d, props)
            cs = codes(out)
            self.assertIn('R5', cs, out)                       # zh 独有键反例命中
            self.assertIn('dict.pay.extra.label', out)
            self.assertIn('缺 en_US 双语', out)
            self.assertNotIn('R7', cs, out)                    # 该键四段+闭集尾段，仅 R5 判
            self.assertEqual(code, 1)

    def test_skeleton_sk1_sk2_dict(self):
        manifest = import_manifest()
        crosscut = (
            ('src/main/resources/messages_zh_CN.properties', 'a=b\n'),
            ('src/main/resources/messages_en_US.properties', 'a=b\n'),
            ('db/migration/V1__init.sql', 'CREATE TABLE users (id BIGINT);\n'),
        )
        with tempfile.TemporaryDirectory() as d_full:
            build_common(Path(d_full, 'shop-common/src/main/java/com/shop/common'), manifest)
            for rel, body in crosscut:
                bash_write(Path(d_full, rel), body)
            code, out = run_check(BC / 'check_skeleton.py', d_full)
            self.assertEqual(code, 0, out)                     # 全集含 Dict 正例零违例
        with tempfile.TemporaryDirectory() as d_miss:
            build_common(Path(d_miss, 'shop-common/src/main/java/com/shop/common'), manifest,
                         drop=('Dict',))
            for rel, body in crosscut:
                bash_write(Path(d_miss, rel), body)
            code, out = run_check(BC / 'check_skeleton.py', d_miss)
            self.assertIn('SK1', codes(out), out)              # 缺 Dict 反例命中
            self.assertIn('i18n.Dict', out)
            self.assertEqual(code, 1)
        with tempfile.TemporaryDirectory() as d_extra:
            build_common(Path(d_extra, 'shop-common/src/main/java/com/shop/common'), manifest,
                         extra=('Foo',))
            for rel, body in crosscut:
                bash_write(Path(d_extra, rel), body)
            code, out = run_check(BC / 'check_skeleton.py', d_extra)
            self.assertIn('SK2', codes(out), out)              # 固定包多出类反例命中
            self.assertIn('多出类 Foo', out)
            self.assertEqual(code, 1)

    def test_skeleton_thin_template_form(self):
        """薄模板形态两态：starter 依赖在、-common 缺席 → 零违例；依赖与 -common 双缺 → SK1。"""
        crosscut = (
            ('src/main/resources/messages_zh_CN.properties', 'a=b\n'),
            ('src/main/resources/messages_en_US.properties', 'a=b\n'),
            ('db/migration/V1__init.sql', 'CREATE TABLE users (id BIGINT);\n'),
        )
        with tempfile.TemporaryDirectory() as d_thin:
            bash_write(Path(d_thin, 'pom.xml'),
                       '<project><artifactId>demo-service</artifactId>\n'
                       '  <dependency><artifactId>mv-boot-starter</artifactId></dependency>\n</project>\n')
            for rel, body in crosscut:
                bash_write(Path(d_thin, rel), body)
            code, out = run_check(BC / 'check_skeleton.py', d_thin)
            self.assertEqual(code, 0, out)                     # 薄模板正例：机制件真源在依赖侧
        with tempfile.TemporaryDirectory() as d_bare:
            for rel, body in crosscut:
                bash_write(Path(d_bare, rel), body)
            code, out = run_check(BC / 'check_skeleton.py', d_bare)
            self.assertIn('SK1', codes(out), out)              # 双缺席反例命中
            self.assertIn('机制件真源二选一', out)
            self.assertEqual(code, 1)

    def test_compose_co1_co5_init_and_co7_untagged(self):
        good = (
            'services:\n'
            '  init-db:\n'
            '    image: "postgres:16"\n'
            '    restart: "no"\n'
            '    environment:\n'
            '      POSTGRES_PASSWORD: "${POSTGRES_PASSWORD}"\n'
            '    deploy:\n'
            '      resources:\n'
            '        limits:\n'
            '          cpus: "0.5"\n'
            '          memory: 512m\n'
            '    logging:\n'
            '      driver: json-file\n'
            '      options:\n'
            '        max-size: "10m"\n'
            '        max-file: "3"\n'
            '  api:\n'
            '    image: "registry.example.com/shop/api:1.0.0-abcdef123456-20260101000000"\n'
            '    restart: unless-stopped\n'
            '    healthcheck:\n'
            '      test: ["CMD-SHELL", "wget -q -O- http://127.0.0.1:8080/health || exit 1"]\n'
            '      interval: 10s\n'
            '      timeout: 5s\n'
            '      retries: 10\n'
            '    deploy:\n'
            '      resources:\n'
            '        limits:\n'
            '          cpus: "1.0"\n'
            '          memory: 1g\n'
            '    logging:\n'
            '      driver: json-file\n'
            '      options:\n'
            '        max-size: "10m"\n'
            '        max-file: "3"\n'
        )
        with tempfile.TemporaryDirectory() as d:
            bash_write(Path(d, 'docker-compose.yml'), good)
            code, out = run_check(DL / 'check_compose.py', d)
            self.assertEqual(code, 0, out)                     # init 容器豁免+合规服务正例零违例

    def test_compose_co7_ff_image_injection_exempt(self):
        """CO7 ${FF_IMAGE} 交付注入引用豁免（deployment-contract 单服务模板形态）正例零违例。"""
        good = (
            'services:\n'
            '  app:\n'
            '    image: "${FF_IMAGE:?FF_IMAGE is required}"\n'
            '    restart: unless-stopped\n'
            '    healthcheck:\n'
            '      test: ["CMD-SHELL", "wget -q -O- http://127.0.0.1:8080/actuator/health/readiness || exit 1"]\n'
            '      interval: 10s\n'
            '      timeout: 5s\n'
            '      retries: 10\n'
            '    deploy:\n'
            '      resources:\n'
            '        limits:\n'
            '          cpus: "1.0"\n'
            '          memory: 1g\n'
            '    logging:\n'
            '      driver: json-file\n'
            '      options:\n'
            '        max-size: "10m"\n'
            '        max-file: "3"\n'
        )
        with tempfile.TemporaryDirectory() as d:
            bash_write(Path(d, 'compose.yml'), good)
            code, out = run_check(DL / 'check_compose.py', d)
            self.assertEqual(code, 0, out)
        with tempfile.TemporaryDirectory() as d:
            bad = (
                'services:\n'
                '  api:\n'
                '    image: "registry.example.com/shop/api"\n'
                '    restart: always\n'
            )
            bash_write(Path(d, 'docker-compose.yml'), bad)
            code, out = run_check(DL / 'check_compose.py', d)
            cs = codes(out)
            self.assertIn('CO1', cs, out)                      # 缺 healthcheck 反例
            self.assertIn('CO5', cs, out)                      # restart: always 反例
            self.assertIn('CO7', cs, out)                      # 无标签镜像反例
            self.assertIn('无标签', out)
            self.assertEqual(code, 1)

    def test_k8s_k5_closed_set_and_untagged(self):
        doc = (
            'apiVersion: apps/v1\n'
            'kind: Deployment\n'
            'metadata:\n'
            '  name: app\n'
            'spec:\n'
            '  template:\n'
            '    spec:\n'
            '      containers:\n'
            '        - name: api\n'
            '          image: "shop/api:1.0"\n'
            '        - name: sidecar\n'
            '          image: "eclipse-temurin:25-jre"\n'
        )
        with tempfile.TemporaryDirectory() as d:
            bash_write(Path(d, 'deployment.yaml'), doc)
            code, out = run_check(DL / 'check_k8s.py', d)
            self.assertIn('K5', codes(out), out)               # 应用镜像坏 Tag 反例命中
            self.assertIn('shop/api:1.0', out)
            self.assertNotIn('eclipse-temurin:25-jre', out)    # 闭集成员（补齐 15 家后）正例不误伤
            self.assertEqual(code, 1)


if __name__ == '__main__':
    unittest.main()
