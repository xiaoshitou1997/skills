package io.github.xiaoshitou1997.starter.web;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class LoginReq {

    @NotBlank(message = "{validation.login.username.notBlank}")
    private String username;

    @NotBlank(message = "{validation.login.password.notBlank}")
    private String password;
}
