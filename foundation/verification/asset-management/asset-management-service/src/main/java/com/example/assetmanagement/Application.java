package com.example.assetmanagement;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;
import org.springframework.boot.persistence.autoconfigure.EntityScan;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;

@SpringBootApplication(scanBasePackages = {"com.example.assetmanagement", "io.github.xiaoshitou1997.starter"})
@ConfigurationPropertiesScan(basePackages = {"com.example.assetmanagement", "io.github.xiaoshitou1997.starter"})
@EnableJpaRepositories(basePackages = {"com.example.assetmanagement", "io.github.xiaoshitou1997.starter"})
@EntityScan(basePackages = {"com.example.assetmanagement", "io.github.xiaoshitou1997.starter"})
public class Application {

    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }
}
