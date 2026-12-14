import base from './playwright.config';

export default {
  ...base,
  use: {
    ...base.use,
    baseURL: process.env.QF_TEST_URL || base.use?.baseURL,
    launchOptions: {
      ...base.use?.launchOptions,
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH,
    },
  },
};
