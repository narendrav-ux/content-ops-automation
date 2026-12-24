/**
 * Bulk stage creator
 * Creates "Episode N" stages one after another in a web-based video review tool.
 * Run it in the browser console on a project page you are allowed to edit.
 * Set START_EP and END_EP first. Refresh the page to stop.
 */
(async function createStages() {
    // ===== CONFIG =====
    const START_EP = 1;
    const END_EP = 10;
    const PREFIX = "Episode ";
    const DELAY_AFTER_CREATE_MS = 1800; // wait for the new card to load
    // ==================

    const sleep = (ms) => new Promise(r => setTimeout(r, ms));

    // React and Vue ignore a plain `.value =`, so use the native setter and fire the events
    function setNativeValue(element, value) {
        const proto = Object.getPrototypeOf(element);
        const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
        if (setter) setter.call(element, value);
        else element.value = value;
        element.dispatchEvent(new Event('input', { bubbles: true }));
        element.dispatchEvent(new Event('change', { bubbles: true }));
    }

    let created = 0;

    for (let ep = START_EP; ep <= END_EP; ep++) {
        const epName = `${PREFIX}${ep}`;
        console.log(`⏳ Creating: ${epName}...`);

        // 1. The visible 'Add stage' button
        const addBtn = Array.from(document.querySelectorAll('div, span, p, button')).find(el => {
            const txt = el.textContent.trim();
            return (txt === 'Add stage' || txt.includes('click to create stage')) && el.offsetParent !== null;
        });
        if (!addBtn) {
            console.error("❌ 'Add stage' button not found. Stopping.");
            break;
        }
        addBtn.click();
        await sleep(800);

        // 2. Fill in the stage name
        const inputBox = document.querySelector('input[placeholder="ex. Animation"]')
            || document.querySelector('input[type="text"]');
        if (!inputBox) {
            console.error("❌ Stage name box not found. Stopping.");
            break;
        }
        inputBox.focus();
        setNativeValue(inputBox, epName);
        await sleep(500);

        // 3. The 'Create' button
        const createBtn = Array.from(document.querySelectorAll('button')).find(
            b => b.textContent.trim() === 'Create' && !b.disabled
        );
        if (!createBtn) {
            console.error(`❌ Create button is not enabled for '${epName}'. Stopping.`);
            break;
        }
        createBtn.click();
        created++;
        console.log(`✅ Created: ${epName}`);

        await sleep(DELAY_AFTER_CREATE_MS);
    }

    const total = END_EP - START_EP + 1;
    if (created === total) {
        console.log(`🎉 All ${total} stages created, ${PREFIX}${START_EP} to ${PREFIX}${END_EP}.`);
    } else {
        console.warn(`⚠️ ${created}/${total} stages created. Fix the error above, set START_EP = ${START_EP + created} and run again.`);
    }
})();
