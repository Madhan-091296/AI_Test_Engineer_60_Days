# Day 38: Mobile Web and Responsive Testing

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

More than half of online shopping happens on phones. Today you test ShopEasy as a phone and tablet user: device emulation, touch, orientation, responsive layouts around breakpoints, a folding menu, page width and tap-target size. You also learn exactly where emulation stops and real devices begin.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Kinds of mobile apps, device emulation, touch and gestures, responsive layouts and breakpoints, limits of emulation, device clouds |
| Hands-on lab | 105 min | Eleven mobile and responsive tests on ShopEasy |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain the kinds of mobile apps and which ones Playwright can test.
2. Emulate phones and tablets, in portrait and landscape, and use touch.
3. Test responsive layouts around breakpoints.
4. Check mobile usability: page width, folding menus, tap targets.
5. Explain what emulation cannot test, and when real devices are needed.

**Before you start.** Day 37 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A food-delivery site's "Place order" button sat under a fixed promo banner on small phones: orders dropped 8% for a week before anyone noticed. A responsive test at 375 px, checking the button was visible and not covered, now runs on every change.

## 1. Kinds of mobile apps, and what Playwright covers

| Type | What it is | Example |
| --- | --- | --- |
| Native | Built for one platform (Kotlin/Java for Android, Swift for iOS) | Most banking apps |
| Hybrid | Web content inside a native shell | Ionic, some Cordova apps |
| Mobile web | A website opened in the phone's browser | m.example.com |
| Cross-platform | One codebase compiled for both | Flutter, React Native |

Playwright tests **mobile web**: websites in a phone-sized browser, with a mobile user agent and touch, on Chromium, and on WebKit (Safari's engine). Native, hybrid and cross-platform apps installed from an app store are not websites, so they are outside what Playwright (and this course) tests (section 5).

What is different about mobile:

- Many devices, screen sizes, OS versions (Android fragmentation).
- Interruptions: calls, notifications, low battery, switching apps.
- Network changes: Wi-Fi to 4G, offline, airplane mode.
- Permissions: camera, location, notifications.
- Gestures: swipe, pinch, long press; orientation changes.
- Installation, update, uninstall; app store rules.
- Battery, memory and data usage.

## 2. Device emulation

> 💡 **In plain words:** device emulation is a costume for the browser: it wears the screen size, the touch screen and the name tag (user agent) of an iPhone, so the website treats it like one. Underneath, it is still a desktop browser.

```python
iphone = playwright.devices["iPhone 13"]
print(iphone)    # viewport, device_scale_factor, is_mobile, has_touch, user_agent, default_browser_type

context = browser.new_context(**iphone)
context = browser.new_context(**playwright.devices["iPhone 13 landscape"])     # turned sideways
context = browser.new_context(viewport={"width": 360, "height": 740}, device_scale_factor=3,
                              is_mobile=True, has_touch=True)                  # your own device
```

```bash
pytest --device "Pixel 7"                         # every test on a Pixel 7
pytest --device "iPhone 13" --browser webkit      # an iPhone with Safari's engine
```

The device list (`playwright.devices`) has over a hundred phones and tablets. Choose the devices your users have (analytics tell you), not all of them.

## 3. Touch and gestures

```python
page.get_by_role("button", name="Add to cart").tap()     # a finger tap (needs has_touch=True)
page.touchscreen.tap(200, 400)                           # tap at a point
page.mouse.wheel(0, 800)                                 # scroll down
page.get_by_text("Footer").scroll_into_view_if_needed()
```

`tap()` fails with "The page does not support tap" when the context has no touch: create it from a device or with `has_touch=True`. Swipes and pinches have no single built-in call; carousels usually also offer buttons or keyboard controls you can test instead.

## 4. Responsive layouts

A responsive page changes layout at **breakpoints**. ShopEasy's product grid has one at 900 px: one column below it, four columns from it. Test the widths around each breakpoint, and check what users notice: the menu folds into a button, nothing is wider than the screen, buttons are big enough to tap (about 44 x 44 px, read with `bounding_box()`), nothing is hidden behind a fixed banner.

## 5. Limits of emulation, and real devices

Emulation is fast, free and good for layout and behaviour. It does **not** give you:

- Real mobile browsers (Safari on iOS, Chrome on Android) and their bugs.
- Real performance: a desktop CPU and network pretending to be a phone.
- Native apps, the camera, fingerprint login, push notifications, app switching, calls and battery.

For those:

- **Device clouds** (BrowserStack, Sauce Labs, LambdaTest, AWS Device Farm) rent real phones and browsers. Many run Playwright tests on real desktop browsers and offer real mobile devices for manual and automated testing.
- **Native apps** (installed from an app store) cannot be driven by Playwright at all: they need a separate mobile app automation tool, which is outside this course.

A practical mix: emulation in every CI run, a handful of key journeys on real devices before each release.

## 6. Hands-on lab (105 min)

Write these tests on ShopEasy, then compare with [course-labs/day38-mobile](../../Real-Time-Project/course-labs/day38-mobile/) (expected: 11 passed):

1. **The breakpoint.** At 375, 768, 899, 900 and 1280 px, count the grid's columns (the distinct `x` positions of the cards): 1, 1, 1, 4, 4.
2. **Four devices.** On an iPhone 13, a Pixel 7, an iPad Mini and an iPhone 13 turned sideways: search, tap Add to cart (logged out: you are sent to log in), and check the page is never wider than the screen.
3. **The folding menu.** On a phone, the menu button says `aria-expanded="false"` and the links are hidden; after a tap, `"true"` and the links are visible.
4. **Tap targets.** Report Add to cart buttons smaller than 44 x 40 px on a phone.

<details><summary>Answer: the eleven tests</summary>

```python
"""Day 38: mobile web and responsive layouts on ShopEasy."""
import pytest
from playwright.sync_api import Browser, expect


@pytest.mark.parametrize("width, columns", [(375, 1), (768, 1), (899, 1), (900, 4), (1280, 4)])
def test_product_grid_columns(browser: Browser, base_url, width, columns):
    """ShopEasy's grid has one breakpoint at 900 px: one column below it, four from it."""
    context = browser.new_context(viewport={"width": width, "height": 900}, base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    cards = page.get_by_test_id("product-card")
    expect(cards).to_have_count(8)
    lefts = {round(card.bounding_box()["x"]) for card in cards.all()}
    assert len(lefts) == columns, f"{width}px: expected {columns} column(s), card x positions {sorted(lefts)}"
    context.close()


@pytest.mark.parametrize("device", ["iPhone 13", "Pixel 7", "iPad Mini", "iPhone 13 landscape"])
def test_shop_on_a_device(playwright, browser: Browser, base_url, device):
    context = browser.new_context(**playwright.devices[device], base_url=base_url)
    page = context.new_page()
    page.goto("/products?q=mouse")
    expect(page.get_by_test_id("product-card")).to_have_count(1)
    page.get_by_role("button", name="Add to cart").tap()                # logged out: sent to log in
    expect(page.get_by_label("Email")).to_be_visible()
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"the page is {overflow}px wider than the screen"
    context.close()


def test_menu_folds_on_small_screens(playwright, browser: Browser, base_url):
    context = browser.new_context(**playwright.devices["iPhone 13"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    menu = page.get_by_role("button", name="Menu")
    expect(menu).to_have_attribute("aria-expanded", "false")
    expect(page.get_by_role("link", name="Help")).to_be_hidden()
    menu.tap()
    expect(menu).to_have_attribute("aria-expanded", "true")
    expect(page.get_by_role("link", name="Help")).to_be_visible()
    context.close()


def test_buttons_are_big_enough_to_tap(playwright, browser: Browser, base_url):
    """A common guideline: tap targets at least about 44 x 44 CSS pixels. Report the small ones."""
    context = browser.new_context(**playwright.devices["iPhone 13"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    small = []
    for button in page.get_by_role("button", name="Add to cart").all():
        box = button.bounding_box()
        if box["height"] < 40 or box["width"] < 44:
            small.append(round(box["height"]))
    print("Add to cart buttons smaller than 44 px high:", len(small), small[:3])
    context.close()
```

</details>

Notice that `test_buttons_are_big_enough_to_tap` **reports** instead of failing: it prints the small buttons. That is deliberate while the team decides whether the 44-pixel guideline is a requirement for ShopEasy. Once it is, replace the `print` with `assert not small, f"{len(small)} buttons are too small to tap"`, so a regression fails the build. A test that never asserts is a measurement, not a check: say which one you are writing.

Extra: run the real-time framework's UI smoke tests on a phone: `pytest -m "smoke and ui" --device "iPhone 13"`. Anything that fails only on the phone is a candidate bug.

## 7. Assignment (due before Day 39)

1. Add a test that the checkout's Place order button is visible and not covered on an iPhone SE (the smallest common screen).
2. Write the five mobile checks you would run on every change, and the three you would run on real devices before a release.
3. Try ShopEasy on your own phone (on the same Wi-Fi, start the app with `SHOPEASY_HOST=0.0.0.0` and open your computer's IP address): list anything emulation did not show.

## 8. Quiz

<details><summary>1. What does `playwright.devices["iPhone 13"]` set?</summary>

Viewport, device scale factor, mobile mode, touch support, user agent and the default browser type.

</details>

<details><summary>2. `tap()` fails with "The page does not support tap". Why?</summary>

The context was created without touch. Use a device descriptor or `has_touch=True`.

</details>

<details><summary>3. Name two things device emulation cannot test.</summary>

Any two of: real mobile browsers' own bugs, real device performance, native apps, camera, fingerprint, push notifications, calls, battery, app switching.

</details>

<details><summary>4. How do you find the columns of a grid in a test?</summary>

Read each card's `bounding_box()` and count the distinct `x` positions.

</details>

## 9. Interview questions with model answers

<details><summary>1. How do you test a website on mobile?</summary>

With Playwright device emulation in CI for key journeys on the phones and tablets our users have, including touch and landscape, plus responsive checks at each breakpoint and visual tests at phone size. Before releases, the most important journeys run on real devices in a device cloud.

</details>

<details><summary>2. What is the difference between emulation and a real device?</summary>

Emulation makes a desktop browser look like a phone (size, touch, user agent): fast and good for layout and behaviour. A real device has the real mobile browser, hardware, performance and interruptions, which find a different class of bugs.

</details>

## 10. Recap

1. Playwright tests mobile **web**; native apps need other tools.
2. Devices give screen size, pixel ratio, touch and user agent; landscape is a device too.
3. Test around every breakpoint; check width, menus and tap targets.
4. `tap()` needs touch: use a device or `has_touch=True`.
5. Emulation in every run; real devices before releases.
