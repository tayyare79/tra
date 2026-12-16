'use strict';
// PW=.../playwright-core node Browser/test-arka-plan.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const {chromium} = require(process.env.PW || 'playwright');
const backgroundChrome = require('./arka-plan.cjs');

async function check() {
  const profiles = new Set();
  for (let i = 0; i < 2; ++i) {
    const browser = await chromium.launch(backgroundChrome({channel:'chrome',args:['--enable-automation']}));
    try {
      const cdp = await browser.newBrowserCDPSession();
      const {arguments: args} = await cdp.send('Browser.getBrowserCommandLine');
      for (const flag of ['--headless=new', '--mute-audio', '--disable-audio-output']) {
        assert(args.includes(flag), flag);
      }
      const dirs = args.filter(a => a.startsWith('--user-data-dir='));
      assert.equal(dirs.length, 1);
      const profile = dirs[0].slice('--user-data-dir='.length);
      assert(fs.existsSync(profile));
      profiles.add(profile);
      assert(os.getPriority() >= 10);
    } finally {
      await browser.close();
    }
  }
  assert.equal(profiles.size, 2);
  for (const profile of profiles) assert(!fs.existsSync(profile));
  console.log('PASS iki ayrı geçici profil, temizlik, headless=new, sessiz, düşük öncelik');
}

check().catch(error => {console.error(error); process.exitCode = 1;});
