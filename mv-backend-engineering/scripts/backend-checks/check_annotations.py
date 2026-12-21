#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G 组：注解与语句禁令机检（注入方式/配置绑定/Lombok/类型通道/事务并发/语句级近似/LLM 门面止步/CORS 通配与凭据并用/格式字段形态约束/校验注解 messageKey/协作对象字段名复数脱节/导出第二份实现/主代码 mock 词形/跨边界打点唯一承载）。

骨架内置机检脚本集——项目初始化即复制进项目、CI 构建期首步执行；判据与 java-guide「构建期机检」条款同源。
用法：python3 check_annotations.py <项目根>
"""
import os
import re
import sys

SKIP_DIRS = {'target', 'build', 'dist', 'out', '.git', '.idea', 'node_modules', '.mv'}

violations = []


def load(p):
    with open(p, encoding='utf-8', errors='surrogateescape') as f:
        return f.read()


def line_of(content, pos):
    return content[:pos].count('\n') + 1


def java_tree(root):
    # 条款域：主代码范围，测试夹具豁免（java-guide「构建期机检」依赖与注入组）
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith('.java'):
                p = os.path.join(dp, fn)
                rel = os.path.relpath(p, root)
                if '/src/test/' in rel.replace(os.sep, '/'):
                    continue
                yield p, rel, load(p)


def domain_of(rel):
    parts = rel.replace(os.sep, '/').split('/')
    return parts[-2] if len(parts) >= 2 else ''


def class_name_of(content):
    m = re.search(r'(?:class|interface|record|enum)\s+(\w+)', content)
    return m.group(1) if m else ''


def check_annotations(root):
    """G1-G16：注解禁令与形态。"""
    for p, rel, content in java_tree(root):
        domain = domain_of(rel)
        cname = class_name_of(content)

        # G1 字段/setter 注入禁令（构造器注入免注解，@Autowired/@Resource 任何出现即违例）
        for m in re.finditer(r'@(Autowired|Resource)\b', content):
            violations.append(('G1', rel, line_of(content, m.start()),
                               '@%s 注入禁用——一律构造器注入（单构造器免注解）' % m.group(1)))
        # G2 @Value 禁令（@ConfigurationProperties 承载配置）
        for m in re.finditer(r'@Value\s*\(', content):
            violations.append(('G2', rel, line_of(content, m.start()),
                               '@Value 禁用——配置绑定走 @ConfigurationProperties'))
        # G3 @Builder 禁用
        for m in re.finditer(r'@Builder\b', content):
            violations.append(('G3', rel, line_of(content, m.start()), '@Builder 禁用'))
        # G4 JPA 实体禁 @Data
        if domain == 'entity' and re.search(r'^@Data\b', content, re.M):
            violations.append(('G4', rel, 1, 'JPA 实体 %s 禁用 @Data（@Getter/@Setter）' % cname))
        # G5 枚举禁 @Setter
        if re.search(r'\benum\s+\w+', content) and '@Setter' in content:
            violations.append(('G5', rel, 1, '枚举 %s 禁用 @Setter' % cname))
        # G6 @Enumerated 限 STRING
        for m in re.finditer(r'@Enumerated\s*\(([^)]*)\)', content):
            if 'EnumType.STRING' not in m.group(1):
                violations.append(('G6', rel, line_of(content, m.start()),
                                   '@Enumerated 限 EnumType.STRING'))
        # G7 Controller 不注入 Repository 与 EntityManager
        if domain == 'controller':
            for m in re.finditer(r'private\s+(?:final\s+)?(?:\w+Repository|EntityManager)\s+\w+', content):
                violations.append(('G7', rel, line_of(content, m.start()),
                                   'Controller 注入 %s——仓储止步 Service' % m.group(1).split()[-1]))
        # G8 Controller 方法返回只认 Result 形态（ResponseEntity 文件下载形态豁免）
        if domain == 'controller':
            for m in re.finditer(r'public\s+([\w.<>,\s]+?)\s+\w+\s*\(', content):
                rt = m.group(1).strip()
                if rt not in ('void',) and not rt.startswith(('Result<', 'Result ', 'ResponseEntity<', 'ResponseEntity ')):
                    violations.append(('G8', rel, line_of(content, m.start()),
                                       'Controller 方法返回类型 %s——只认 Result 形态' % rt))
        # G9 Page 族止步 Service：controller 域禁触碰 PageImpl/Pageable/PageRequest/Page
        if domain == 'controller':
            for m in re.finditer(r'\b(PageImpl|Pageable|PageRequest)\b|(?<![\w.])Page<', content):
                violations.append(('G9', rel, line_of(content, m.start()),
                                   'Page 族 %s 出现在 controller——止步 Service 内部' % m.group(0).strip()))
        # G10 @Transactional 限 Service 层
        if '@Transactional' in content and not re.match(r'^\w+Service\.java$', os.path.basename(rel)) \
                and domain != 'service':
            violations.append(('G10', rel, 1,
                               '@Transactional 出现在 %s（%s）——事务注解限 Service 层' % (cname, rel)))
        # G11 JdbcTemplate 与裸 JDBC 通道禁令
        for m in re.finditer(r'\bJdbcTemplate\b', content):
            violations.append(('G11', rel, line_of(content, m.start()),
                               'JdbcTemplate 禁用——数据访问走 Repository'))
        # G12 Executors 工厂方法禁用
        for m in re.finditer(r'\bExecutors\.\w+', content):
            violations.append(('G12', rel, line_of(content, m.start()),
                               'Executors 工厂禁用——线程池显式 new ThreadPoolExecutor'))
        # G13 SimpleDateFormat 不作 static 字段
        for m in re.finditer(r'private\s+(?:static\s+|static\s+final\s+)*SimpleDateFormat\s', content):
            violations.append(('G13', rel, line_of(content, m.start()),
                               'SimpleDateFormat 不作 static 字段（线程不安全）'))
        # G15 主代码禁 new ObjectMapper()/new JsonMapper() 自建实例
        for m in re.finditer(r'new\s+(?:ObjectMapper|JsonMapper)\s*\(', content):
            violations.append(('G15', rel, line_of(content, m.start()),
                               '自建 ObjectMapper/JsonMapper——JSON 契约唯一声明点 JsonMapper 容器单例'))
        # G16 @Async 必须显式 executor
        for m in re.finditer(r'@Async\b\s*(\([^)]*\))?', content):
            arg = m.group(1)
            if arg is None or arg in ('()',):
                violations.append(('G16', rel, line_of(content, m.start()),
                                   '@Async 未显式指定 executor'))
        # G17 通配符 import 禁令
        for m in re.finditer(r'^import\s+[\w.]+\.\*;', content, re.M):
            violations.append(('G17', rel, line_of(content, m.start()),
                               '通配符 import 禁用'))
        # G18 日志文案中文字符拦截（日志文案一律英文）
        for m in re.finditer(r'log\.\w+\(\s*"[^"]*[一-鿿][^"]*"', content):
            violations.append(('G18', rel, line_of(content, m.start()),
                               '日志文案含中文——日志文案一律英文'))
        # G19 System.out 禁令
        for m in re.finditer(r'\bSystem\.out\.print', content):
            violations.append(('G19', rel, line_of(content, m.start()),
                               'System.out 禁用——一律 SLF4J 日志'))


def check_code_comments(root):
    """G20 代码零注释（行注释、块注释、Javadoc 全拦截；URL 的 :// 不误伤）。"""
    for p, rel, content in java_tree(root):
        for m in re.finditer(r'(?<!:)//(?!/).*', content):
            violations.append(('G20', rel, line_of(content, m.start()),
                               '行注释禁用——代码零注释（判据见 java-guide「构建期机检」语句级组）'))
        for m in re.finditer(r'/\*+?', content):
            violations.append(('G20', rel, line_of(content, m.start()),
                               '块注释/Javadoc 禁用——代码零注释'))


def check_contract_channels(root):
    """G21-G28：收口唯一性、通道止步与成对判据（文本级近似）。"""
    for p, rel, content in java_tree(root):
        domain = domain_of(rel)
        basename = os.path.basename(rel)
        cname = class_name_of(content)
        # G21 JsonMapper bean 声明唯一落 -common JacksonConfig
        if re.search(r'@Bean[^}]*\bJsonMapper\b', content, re.S) and 'JacksonConfig' not in rel:
            violations.append(('G21', rel, 1,
                               'JsonMapper bean 声明唯一落 -common JacksonConfig'))
        # G22 业务失败收口 Asserts：-common 外禁直接 new ServiceException
        if 'common' not in rel.replace(os.sep, '/').split('/'):
            for m in re.finditer(r'new\s+ServiceException\s*\(', content):
                violations.append(('G22', rel, line_of(content, m.start()),
                                   '业务失败一律经 Asserts，不直接 new ServiceException'))
        # G23 业务包内继承 RuntimeException 只有 ServiceException
        if 'common' not in rel.replace(os.sep, '/').split('/'):
            for m in re.finditer(r'extends\s+RuntimeException', content):
                if cname != 'ServiceException':
                    violations.append(('G23', rel, line_of(content, m.start()),
                                       '业务包内继承 RuntimeException 的类只有 ServiceException'))
        # G24 EntityManager 止步 repository（java-guide「数据库与事务」——Service 与 Controller 不出现）
        if domain != 'repository' and re.search(r'\bEntityManager\b', content):
            violations.append(('G24', rel, 1,
                               'EntityManager 止步 repository（现 %s）' % (domain or '包外')))
        # G25 @Scheduled 所在类名 XxxJob
        if '@Scheduled' in content and not re.match(r'^\w+Job\.java$', basename):
            violations.append(('G25', rel, 1,
                               '@Scheduled 方法所在类须 XxxJob（现 %s）' % cname))
        # G26 equals/hashCode 成对覆盖
        has_equals = re.search(r'\bequals\s*\(\s*(?:Object|@Nullable\s+Object)', content)
        has_hash = re.search(r'\bhashCode\s*\(', content)
        if has_equals and not has_hash:
            violations.append(('G26', rel, 1,
                               '%s 覆盖 equals 未覆盖 hashCode——成对覆盖' % cname))
        # G27 日志参数字符串拼接（占位符 {} 承载参数）
        for m in re.finditer(r'log\.(?:info|warn|error|debug)\s*\([^)]*"\s*\+', content):
            violations.append(('G27', rel, line_of(content, m.start()),
                               '日志参数字符串拼接——占位符 {} 承载参数'))


def check_integration_boundary(root):
    """G28 线格式件不出包：integration 包内载体被包外 import（{系统词}Client 门面豁免）。"""
    integration_classes = {}
    for p, rel, content in java_tree(root):
        parts = [x for x in rel.replace(os.sep, '/').split('/') if x]
        if 'integration' in parts:
            m = re.search(r'(?:class|record|interface)\s+(\w+)', content)
            if m and not m.group(1).endswith('Client'):
                integration_classes[m.group(1)] = rel
    if not integration_classes:
        return
    for p, rel, content in java_tree(root):
        parts = [x for x in rel.replace(os.sep, '/').split('/') if x]
        if 'integration' in parts:
            continue
        for m in re.finditer(r'import\s+[\w.]+\.integration\.[\w.]+\.(\w+);', content):
            cls = m.group(1)
            if cls in integration_classes:
                violations.append(('G28', rel, line_of(content, m.start()),
                                   '线格式件 %s 被 integration 包外引用——包外只见 {系统词}Client 门面' % cls))


def check_llm_facade(root):
    """G29 LLM 通道类型止步 integration 门面内：ChatClient/ChatModel 在 integration 包外出现即拦
    （spring-guide「LLM 集成」——一切模型调用从 ChatClient 起步、消费止步集成出口门面 LlmClient，业务代码经门面消费）。"""
    for p, rel, content in java_tree(root):
        parts = rel.replace(os.sep, '/').split('/')
        if 'integration' in parts:
            continue
        for m in re.finditer(r'\b(?:ChatClient|ChatModel)\b', content):
            violations.append(('G29', rel, line_of(content, m.start()),
                               'LLM 通道类型 %s 止步 integration 门面内——业务代码经 LlmClient 门面消费模型能力' % m.group(0)))


def check_cors_wildcard(root):
    """G30 CORS 通配来源与凭据并用禁令：allowedOrigins/allowedOriginPatterns 通配与 allowCredentials(true)
    同文件并存即拦（spring-guide「认证配置」——显式白名单来源，不放开 * 与凭据并用的组合）。"""
    for p, rel, content in java_tree(root):
        wildcard = re.search(r'allowedOrigin(?:s|Patterns)\s*\([^)]*[\'"]\*{1,2}[\'"]', content)
        creds = re.search(r'allowCredentials\s*\(\s*true\s*\)', content)
        if wildcard and creds:
            violations.append(('G30', rel, 1,
                               'CORS 通配来源与凭据并用——显式白名单来源，不放开 * 与凭据并用'))


FORMAT_FIELD_WORDS = re.compile(r'(?:phone|mobile|email|url)', re.I)


def check_format_field_patterns(root):
    """G31 格式字段形态约束必配：request 包载体字段名含 phone/mobile/email/url（大小写不敏感）必须带
    @Pattern——可选字段允许 null 但形态必须约束（@Pattern 单独即可，不必捆绑 @NotBlank）；
    必填而无 @Pattern、格式字段零校验注解，两种形态都拦
    （java-guide「入口校验」——格式类字段 RFC/区域标准全形态，不降级为长度校验）。"""
    for p, rel, content in java_tree(root):
        parts = rel.replace(os.sep, '/').split('/')
        if 'request' not in parts:
            continue
        fields = list(re.finditer(r'private\s+[\w.<>,\s]+?\s+(\w+)\s*;', content))
        for i, m in enumerate(fields):
            fname = m.group(1)
            if not FORMAT_FIELD_WORDS.search(fname):
                continue
            # 注解窗口锚定上一字段声明结束——不用 max(rfind ; { })：注解正则字面里的花括号会截断窗口
            if i > 0:
                start = fields[i - 1].end()
            else:
                brace = content.rfind('{', 0, m.start())
                start = brace + 1 if brace != -1 else 0
            window = content[start:m.start()]
            if '@Pattern' not in window:
                violations.append(('G31', rel, line_of(content, m.start()),
                                   '格式字段 %s 缺 @Pattern——RFC/区域标准全形态校验，不降级为长度校验、选填不豁免' % fname))


def _constraint_annotation_names(content, custom):
    """约束注解两源机械可导（零注解名单，同 R7 校验约束词判据）：
    ①jakarta/hibernate validation 包导入（通配 import 已被语句级禁令排除）；
    ②项目自定义约束——@Constraint 元注解声明的注解名（全域收集）。"""
    names = set(re.findall(
        r'import\s+(?:jakarta\.validation\.constraints|org\.hibernate\.validator\.constraints)\.(\w+)\s*;',
        content))
    return names | custom


def check_validation_message_keys(root):
    """G32 校验注解键插值必配：request 包内凡约束注解必带 `message = "{...}"` 标准插值键
    （stock 注解原生承载：Hibernate 插值 → FieldError code → MessageSourceAccessor 渲染链）；
    自定义约束可用声明默认键（@Constraint 声明体内 message="{...}"）——约束注解两源机械可导
    （jakarta/hibernate validation 导入 + @Constraint 元注解声明），零注解名单
    （java-guide「入口校验」；@Valid/@Validated 非约束注解不在域）。"""
    custom = set()
    custom_default_key = set()
    for p, rel, content in java_tree(root):
        if re.search(r'@Constraint\s*\(', content):
            decls = list(re.finditer(r'@interface\s+(\w+)', content))
            for i, dm in enumerate(decls):
                custom.add(dm.group(1))
                seg_end = decls[i + 1].start() if i + 1 < len(decls) else len(content)
                if re.search(r'message\s*\(\s*\)\s*default\s*"\{', content[dm.start():seg_end]):
                    custom_default_key.add(dm.group(1))
    for p, rel, content in java_tree(root):
        parts = rel.replace(os.sep, '/').split('/')
        if 'request' not in parts:
            continue
        names = _constraint_annotation_names(content, custom)
        for m in re.finditer(r'@(\w+)\b', content):
            name = m.group(1)
            if name not in names:
                continue
            args, end = _annotation_args(content, m.end())
            if re.search(r'message\s*=\s*"\{', args) or name in custom_default_key:
                continue
            violations.append(('G32', rel, line_of(content, m.start()),
                               '校验注解 @%s 缺 message 键插值——每个规则声明 "{validation.{entity}.{field}.{constraint}}"（stock 注解 message 属性标准形态）' % name))


def _annotation_args(content, start):
    i = start
    while i < len(content) and content[i] in ' \t\r\n':
        i += 1
    if i >= len(content) or content[i] != '(':
        return '', i
    return _balanced_parens(content, i)


def _balanced_parens(content, start):
    depth = 0
    for i in range(start, len(content)):
        c = content[i]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return content[start + 1:i], i
    return '', -1


COLLECTION_TYPE_PREFIX = ('List', 'Set', 'Map', 'Collection', 'Iterable', 'Queue', 'Deque')
SCALAR_TYPE_PREFIX = ('String', 'Long', 'Integer', 'Boolean', 'BigDecimal', 'Double', 'Float',
                      'int', 'long', 'boolean', 'short', 'byte', 'char', 'double', 'float')


def check_collaborator_field_names(root):
    """G34 协作对象字段名重合校验（通用形态判据，非枚举词表）：私有 final 引用字段（构造器注入
    协作对象）名字必须=类型名小驼峰——「功能即类型整体语义时名字与类型名重合，可机械核对」（L83 本体）；
    功能特化/同类型多实例的例外须经 @Qualifier 对应（L83 原文要求）——名字不重合且注入点无 @Qualifier
    即拦，不给改名建议以外的第三条路。集合类型字段豁免（集合与分页变量的语义，L83 明文）；
    标量/包装类型字段不在协作对象域；enum 常量字段（如 ErrorCodeEnum 的 HttpStatus/int 数据字段）不是容器注入协作者，豁免本判据。"""
    for p, rel, content in java_tree(root):
        # 只豁免真实 enum 声明文件（行首声明），字符串/注释里的 enum token 不构成豁免
        if re.search(r'(?m)^\s*(?:(?:public|protected|private|abstract|final|static|sealed|non-sealed)\s+)*enum\s+\w+', content):
            continue
        for m in re.finditer(r'private\s+final\s+([\w.<>,\s]+?)\s+(\w+)\s*;', content):
            type_name = m.group(1).strip()
            name = m.group(2)
            base = type_name.split('<')[0].strip()
            if base.startswith(COLLECTION_TYPE_PREFIX) or base.startswith(SCALAR_TYPE_PREFIX):
                continue
            lower_camel = type_name[0].lower() + type_name[1:]
            if name == lower_camel:
                continue
            if re.search(r'@Qualifier\s*\([^)]*\)\s+[\w.<>,\s]+?\b' + re.escape(name) + r'\b', content):
                continue
            violations.append(('G34', rel, line_of(content, m.start()),
                               '协作对象字段名 %s 不重合类型 %s——名字从类型小驼峰 %s，功能特化/多实例须经 @Qualifier 对应'
                               % (name, base, lower_camel)))


POI_WORKBOOK = re.compile(r'\b(XSSFWorkbook|SXSSFWorkbook|HSSFWorkbook|WorkbookFactory)\b')


def check_export_second_impl(root):
    """G35 导出第二份实现禁令：导出走 -common 机制件（CsvExporter，流式+公式注入防御+下载头收敛），
    业务模块直用 POI Workbook（XSSF/SXSSF/HSSF/WorkbookFactory）或手写 text/csv 媒体类型即拦——
    第二份导出实现即设计错误（java-guide「导出」）；-common 机制模块豁免（Excel 分化实现在机制内扩展）。"""
    for p, rel, content in java_tree(root):
        if any(part.endswith('-common') for part in rel.replace(os.sep, '/').split('/')):
            continue
        m = POI_WORKBOOK.search(content)
        if m:
            violations.append(('G35', rel, line_of(content, m.start()),
                               '业务模块直用 %s——导出走统一机制件（CsvExporter），Excel 分化实现在机制内扩展' % m.group(1)))
        m = re.search(r'"text/csv', content)
        if m:
            violations.append(('G35', rel, line_of(content, m.start()),
                               '业务模块手写 text/csv——CSV 响应头与文件名编码收敛在机制件（CsvExporter.response），第二份导出实现即设计错误'))


MOCK_WORD = re.compile(r'\bmock\w*\b', re.IGNORECASE)


def check_mock_in_main(root):
    """G36 主代码 mock 词形禁令：替身只存在于网络边界外（第三方桩服务）与测试代码内，
    主代码（src/main）出现 mock 词形（类名/字段名/方法名/字符串，case-insensitive，按文件单次）
    即拦——禁止 mock 分支、mock 开关、条件切换假实现侵入业务代码（backend-testing「外部依赖替身」）。"""
    for p, rel, content in java_tree(root):
        if '/src/test/' in rel.replace(os.sep, '/'):
            continue
        m = MOCK_WORD.search(content)
        if m:
            violations.append(('G36', rel, line_of(content, m.start()),
                               '主代码出现 mock 词形 %s——替身只存在于网络边界外（第三方桩服务）与测试代码，禁止 mock 分支/开关侵入业务代码' % m.group(0)))


MICROMETER_FQN = re.compile(r'\bio\.micrometer\b')


def check_boundary_metrics_only(root):
    """G37 跨边界打点唯一承载禁令：跨边界监控两层计数只经 boundary 机制件 BoundaryMetrics 承载
    （出站经集成出口门面、入站由 Filter 与 Advice 自动承载），业务模块直用 Micrometer API 即拦——
    io.micrometer 全族 import/FQN 一处命中即违例（MeterRegistry/Counter/Timer/@Timed/Observation
    一族全覆盖，不作成员枚举），按文件单次——第二份打点实现即设计错误
    （java-guide「跨边界监控两层计数」打点位置唯一句）；common/boundary 包路径豁免
    （机制件自身是 Micrometer 唯一声明点；薄模板形态机制件在依赖侧，本地无源码不进扫描）。"""
    for p, rel, content in java_tree(root):
        if '/common/boundary/' in rel.replace(os.sep, '/'):
            continue
        m = MICROMETER_FQN.search(content)
        if m:
            violations.append(('G37', rel, line_of(content, m.start()),
                               '业务代码直用 Micrometer（%s）——跨边界打点唯一承载 BoundaryMetrics 机制件，业务调用点直接打点即违例' % m.group(0)))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.isdir(root):
        print('项目根不存在：%s' % root, file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(root)

    check_annotations(root)
    check_code_comments(root)
    check_contract_channels(root)
    check_integration_boundary(root)
    check_llm_facade(root)
    check_cors_wildcard(root)
    check_format_field_patterns(root)
    check_validation_message_keys(root)
    check_collaborator_field_names(root)
    check_export_second_impl(root)
    check_mock_in_main(root)
    check_boundary_metrics_only(root)

    if violations:
        print('注解与语句机检：%d 处违例' % len(violations))
        for code, rel, line, msg in sorted(violations):
            print('  [%s] %s:%d %s' % (code, rel, line, msg))
        sys.exit(1)
    print('注解与语句机检：通过（零违例）')


if __name__ == '__main__':
    main()
