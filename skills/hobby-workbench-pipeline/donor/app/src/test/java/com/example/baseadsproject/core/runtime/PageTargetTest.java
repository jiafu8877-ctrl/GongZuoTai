package com.example.baseadsproject.core.runtime;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class PageTargetTest {
    @Test
    public void pageFieldNamesDecrypt() {
        PageFields fields = new PageFields();
        assertEquals("app_url", fields.urlKey());
        assertEquals("app_fullScreen", fields.fullScreenKey());
    }
}
