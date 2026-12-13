/*
 * Filter one known, harmless jsdom warning emitted by bgutil-ytdlp-pot-provider.
 * All other Node.js console errors are left untouched.
 */
'use strict';

const originalError = console.error.bind(console);
const canvasWarning =
    "Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package";

console.error = (...args) => {
    const message = args.map((value) => {
        if (typeof value === 'string') return value;
        if (value && typeof value.message === 'string') return value.message;
        return String(value);
    }).join(' ');

    if (message.includes(canvasWarning)) {
        return;
    }

    originalError(...args);
};
