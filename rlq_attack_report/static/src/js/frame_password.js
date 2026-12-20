/** @odoo-module **/
// Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
// Copyright (C) 2026 Rencontres Linux au Quebec contributors
// Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
//
// The password of the encrypted reports is typed once: the frame gives it here after a successful decryption, and asks for it when the next
// report is opened. Kept in memory only (never stored, never sent to the server): forgotten when the tab is reloaded or closed.
// The messages have the same form as those of rlq_update_report, but each module answers its own frames: the two passwords are kept apart.
// Only the frames of /rlq_attack_report/ are answered. They are sandboxed, so their origin is "null" and only "*" can reach them: the
// answer goes to the very window that asked.
let knownPassword = null;

window.addEventListener("message", (event) => {
    const kind = event.data && event.data.rlqUpdateReport;
    if (!kind || event.origin !== "null") {
        return;
    }
    const frames = [...document.querySelectorAll('iframe[src^="/rlq_attack_report/"]')];
    if (!frames.some((frame) => frame.contentWindow === event.source)) {
        return;
    }
    if (kind === "password" && typeof event.data.password === "string") {
        knownPassword = event.data.password;
    } else if (kind === "ask" && knownPassword !== null) {
        event.source.postMessage({ rlqUpdateReport: "known", password: knownPassword }, "*");
    }
});
