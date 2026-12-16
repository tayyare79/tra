'use strict';
const os = require('node:os');

// Playwright's launch() creates and removes a separate temporary user-data-dir.
// Keep headless=true for Playwright's other defaults and select new headless explicitly.
module.exports = function backgroundChrome(options = {}) {
  if (os.getPriority() < 10) os.setPriority(10);
  return {
    ...options,
    headless: true,
    args: [...(options.args || []), '--headless=new', '--mute-audio', '--disable-audio-output'],
  };
};
