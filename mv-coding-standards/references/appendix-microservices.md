# 附录：微服务形态（暂缓启用）

> 本卷归档微服务形态的全部条款。当前规范主线只支持单体（双端单体验证过的形态）；团队真实出现多服务需求时，把本卷条款升回正文并按条款改造 demo。升回时逐条与当期正文校准措辞，不直接整卷粘贴。

## 模块命名

| 后缀 | 语义 | 形态与拆分判据 |
|---|---|---|
| `-api` | 跨服务契约：`InternalXxxApi` 接口与 `Internal` 载体 | 库；被其他服务消费才建（跨数据边界判据见「服务间调用契约」） |

切片词在微服务形态下回归正文语义：接入层端入口（`user`/`admin` 切片）与域服务（域词切片）属两个功能层级，微服务双端项目可同时存在，端入口聚合域服务对外。

## 服务暴露面：internal 面

所有暴露面统一 `/api/v1` 根。internal 面向其他微服务：实现 `InternalXxxController` 落 `controller/internal/`，端点为 `/api/v1/internal/{资源}` 形态（资源段规则同 web 面），面级匹配（安全配置等）用 `/api/v1/internal/**`。面词前缀族全名单：`InternalXxxApi`/`InternalXxxController`/`InternalXxx` 载体、`ExternalXxxController`/`ExternalXxx` 载体——类名互不同名，bean 名无冲突。internal 面载体一律 `Internal` 前缀并按端点动作命名（`InternalCreateUserRequest`、`InternalGetUserResponse`）。springdoc 不导出 internal 面。

载体命名机检在微服务形态下，动作词正则的面前缀可选段恢复为 `((Internal|External))?`。

## 服务间调用契约（-api 模块与 Feign）

跨数据边界的服务间调用统一走 OpenFeign（`spring-cloud-starter-openfeign`），不用 RestClient 直调其他自家服务；跨数据边界的判据是**各守各的数据库且不共享 ORM 层**——暴露 `-api` 的目的就是不让消费方随意访问数据库，同一仓库内多入口共享 `-orm` 模块（同一数据库）时数据访问本就共享，不建 `-api`、不走 Feign，入口间经共享 `-orm` 的 service 进程内协作；微服务形态统一 Nacos 做注册中心（`spring-cloud-starter-alibaba-nacos-discovery`，Spring Cloud Alibaba 版本对齐 Spring Cloud 列车），Feign 服务名寻址经注册中心解析，不引 Nacos 配置中心——配置统一 env 注入。提供方声明 `-api` 模块（`shop-order-service` → `shop-order-api`），构建发包共享；消费方仅以 Maven 依赖引用该模块、注入契约接口调用——不复制契约源码，不定义对方契约，不引提供方 `-service`/`-orm` 模块。api 模块包根按包根映射（`shop.orderapi`）：契约接口落包根，`request/` 放 `@Data` 请求载体（`Internal` 前缀），`response/` 放 record 响应载体（`Internal` 前缀）。契约接口标注 `@FeignClient(name = 目标服务名)`（服务名即 `spring.application.name`，五名同串），方法标 Spring MVC 注解，注解即契约；契约方法出参统一 `Result<InternalXxxResponse>` 包装（与 web 面包络同规），api 模块依赖 `-common` 取 `Result`。GET 查询条件载体经 `@SpringQueryMap` 传参；消费方 Feign 调用透传请求 locale——`RequestInterceptor` 把 `LocaleContextHolder` 解析出的 locale 写入 `Accept-Language`，提供方按其渲染 envelope message；上游 envelope 非成功（`data` 缺省）时消费方透传 `code` 与 `message`，不吞码、不自行编造错误文案。契约接口不标类级 `@RequestMapping`（SC 2025.1 起 `SpringMvcContract` 直接拒绝契约上的类级映射），路径全量写在方法注解；消费方显式引入 `spring-cloud-starter-loadbalancer`；消费方类路径有 spring-data 时，openfeign 5.0.x 的默认 Encoder/Decoder 两个条件源互斥失效，消费方经 `@EnableFeignClients(defaultConfiguration = ...)` 自持 Jackson 编解码器——编解码配置类不加 `@Configuration`（组件扫描会把同批 bean 在主上下文重复实例化、拦截器双注册），只经 defaultConfiguration 实例化于 Feign 子上下文；编码解码的 mapper 注入容器那只（Boot 自动装配，与 HTTP 层同源同契约），不自建实例。提供方应用自身的 Feign 客户端扫描会为自己的契约接口注册自指客户端，不注入即无网络行为，属机制产物，不据此拆包或排除扫描。

```java
@FeignClient(name = "order-service")
public interface InternalOrderApi {

    @GetMapping("/api/v1/internal/orders/{id}")
    Result<InternalOrderResponse> getOrder(@PathVariable Long id);

    @PostMapping("/api/v1/internal/orders")
    Result<InternalCreateOrderResponse> create(@RequestBody InternalCreateOrderRequest request);
}
```

机制契约（公开通用数据端点，如字典）不做服务账号 Basic 校验：契约接口自声明 `CONTEXT_ID` 常量，消费方 Basic 拦截器按 `template.feignTarget().name()` 豁免该 contextId，魔法串不落业务配置。

## 跨界信封零信任（消费方侧）

跨服务消费方对上游 envelope 零信任，断言分两层：结构断言在解码器边界——`Result` 信封在消费方代码中的唯一来源是 Feign 调用（内部调用只走 Feign），解码器即 envelope 唯一入口、结构断言一处即全覆盖：Feign 解码器将 204 归一为成功空包络（`Result.success()`），2xx 空体、解析绑定失败与结构不完备信封（`code` 出六位域、`message` 缺失）属上游契约违例、在边界抛 `COMMON_UPSTREAM_INVALID`，消费方拿到的 envelope 恒非 null 且结构完备，无需空判；结构断言在绑定后的本方类型上做（缺失字段经类型缺省即拦），不走树模型；Jackson 异常统一归 `COMMON_UPSTREAM_INVALID`（502 契约违例语义）。业务成败判定不进解码器、也收编进固定件不落业务代码：重包装端点经 `Result.map` 一行完成——失败保码换型（`fail(上游 code, 上游 message)` 重铸泛型，泛型不变上游 envelope 不能直返本方载体形态）、成功映射 data 重包装；同形通用载体响应原样直返透传（不吞码不翻译）。解码器断言成败即吞上游 code，成败语义只在消费方形态（map 或直返）中表达。非 2xx 由 ErrorDecoder 抛 `FeignException`，消费方声明直通处理器回写原始 envelope——上游失败响应的字节原样透传（保上游 code/message/HTTP status/locale 渲染，不重解析不重译），无 body 的传输层异常归一 `COMMON_SERVICE_UNAVAILABLE`；上游 2xx 失败信封（防御路径）按包络码走 200，客户端以 code 为准。

`Result` 固定件在该形态下增补两个成员（有真实消费点才存在）：

```java
// 重包装端点失败路径保码透传：泛型不变，上游 envelope 不能直返本方载体形态
public static <T> Result<T> fail(int code, String message) {
    return new Result<>(code, message, null);
}

// 重包装端点一行完成：失败保码换型（fail 重铸泛型），成功映射 data 重包装；
// isSuccess 判定收编在此，业务代码不再手写断言分支
public <R> Result<R> map(Function<T, R> fn) {
    return isSuccess() ? success(fn.apply(data)) : fail(code, message);
}
```

## 服务组件分包与消费

服务组件按所在模块的业务功能命名（判据同正文「服务组件按模块」条款）。前后台分属独立服务时分包不存在——后台模块在提供方服务内，消费方经 `-api` 契约（`InternalUserApi`）调用，不见服务类。`internal` 是服务间暴露面词（`/api/v1/internal/**` 面级匹配与 `InternalXxx` 载体前缀），只属多服务形态，不作模块分包词。

## 字典端点跨服务消费

跨服务消费经内部契约的通用方法 `GET /api/v1/internal/dicts/{枚举名}`（`InternalDictApi.getByName` 一个方法承载全部值域，不为值域在契约加专用方法），机制端点不做服务账号 Basic 校验；提供方 SecurityConfig 对 `/api/v1/internal/dicts/**` 放行、置于 `/api/v1/internal/**` hasRole 之前。
