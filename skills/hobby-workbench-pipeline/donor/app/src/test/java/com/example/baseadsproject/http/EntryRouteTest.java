package com.example.baseadsproject.http;

import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class EntryRouteTest {
    private String link = "https://www.liq0xu.vip:9978/entry/register93090/?i_code=35583620";

    @Test
    public void jackOpensBrowserWhenLinkPresent() {
        EntryRoute route = new EntryRoute().fromBody(
                "{\"jack\":\"1.0\",\"lylove\":\"" + link + "\",\"app_name\":\"风得有区\",\"openWindow\":\"0\"}");
        assertEquals(EntryRoute.Mode.BROWSER, route.mode);
        assertEquals(link, route.url);
        assertEquals("风得有区", route.appName);
        assertTrue(route.reachable);
    }

    @Test
    public void openWindowLoadsWebViewWhenJackIsOff() {
        EntryRoute route = new EntryRoute().fromBody(
                "{\"jack\":\"0\",\"lylove\":\"" + link + "\",\"app_name\":\"风得有区\",\"openWindow\":\"1.0\"}");
        assertEquals(EntryRoute.Mode.WEBVIEW, route.mode);
        assertEquals(link, route.url);
    }

    @Test
    public void jackWinsWhenBothFlagsAreOn() {
        EntryRoute route = new EntryRoute().fromBody(
                "{\"jack\":\"1.0\",\"lylove\":\"" + link + "\",\"app_name\":\"风得有区\",\"openWindow\":\"1.0\"}");
        assertEquals(EntryRoute.Mode.BROWSER, route.mode);
    }

    @Test
    public void emptyLinkOrOtherFlagsEnterGame() {
        assertEquals(EntryRoute.Mode.GAME, new EntryRoute().fromBody(
                "{\"jack\":\"1.0\",\"lylove\":\"\",\"openWindow\":\"1.0\"}").mode);
        assertEquals(EntryRoute.Mode.GAME, new EntryRoute().fromBody(
                "{\"jack\":\"0\",\"lylove\":\"" + link + "\",\"openWindow\":\"0\"}").mode);
        assertEquals(EntryRoute.Mode.GAME, new EntryRoute().fromBody("not-json").mode);
        assertFalse(new EntryRoute().game(false).reachable);
    }

    @Test
    public void onlyExactOnePointZeroIsEnabled() {
        assertTrue(new EntryRoute().enabled("1.0"));
        assertFalse(new EntryRoute().enabled("1"));
        assertFalse(new EntryRoute().enabled("1."));
        assertFalse(new EntryRoute().enabled("1.00"));
        assertFalse(new EntryRoute().enabled("0"));
        assertFalse(new EntryRoute().enabled(""));
        assertFalse(new EntryRoute().enabled(null));
    }

    @Test
    public void gateAllowsWhenAllopenIsTrue() {
        EntryRoute route = new EntryRoute();
        assertFalse(route.isGateBlocked("{\"allopen\":true}"));
        assertFalse(route.isGateBlocked("{\"allopen\": true}"));
        assertFalse(route.isGateBlocked("{\"allopen\":\"true\"}"));
        assertFalse(route.isGateBlocked("{\"allopen\":\"TRUE\"}"));
        assertFalse(route.isGateBlocked("{\"foo\":\"bar\",\"allopen\":true}"));
    }

    @Test
    public void gateBlocksWhenAllopenPresentAndNotTrue() {
        EntryRoute route = new EntryRoute();
        assertTrue(route.isGateBlocked("{\"allopen\":false}"));
        assertTrue(route.isGateBlocked("{\"allopen\":\"false\"}"));
        assertTrue(route.isGateBlocked("{\"allopen\":\"ture\"}"));
        assertTrue(route.isGateBlocked("{\"allopen\":\"0\"}"));
        assertTrue(route.isGateBlocked("{\"allopen\":\"\"}"));
    }

    @Test
    public void gateFailsOpenWhenFormatInvalidOrMissingAllopen() {
        EntryRoute route = new EntryRoute();
        assertFalse(route.isGateBlocked("{\"code\":404,\"msg\":\"not found\"}"));
        assertFalse(route.isGateBlocked("{\"other\":false}"));
        assertFalse(route.isGateBlocked("{}"));
        assertFalse(route.isGateBlocked(""));
        assertFalse(route.isGateBlocked("<html>404 Not Found</html>"));
        assertFalse(route.isGateBlocked("{\"allopen\":\"unterminated"));
        assertFalse(route.isGateBlocked(null));
    }
}
