package app.request;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class SaveSampleReq {

    @NotBlank(message = "{validation.sample.name.notblank}")
    @Size(max = 120, message = "{validation.sample.name.size}")
    private String name;

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }
}
