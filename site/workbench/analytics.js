'use strict';
/* Shared Google Tag Manager: load only on the production domain after affirmative analytics consent. */
(function () {
  if (location.hostname !== 'fileilotfvm.pages.dev' || !window.gtag || !window.dataLayer ||
      !document.querySelector('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]')) return;
  window.googlefc = window.googlefc || {};
  window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
  window.googlefc.callbackQueue.push({CONSENT_MODE_DATA_READY: function () {
    var fc = window.googlefc;
    var statuses = fc.ConsentModePurposeStatusEnum;
    var consent = fc.getGoogleConsentModeValues && fc.getGoogleConsentModeValues();
    if (!statuses || !consent || consent.analyticsStoragePurposeConsentStatus !== statuses.CONSENT_MODE_PURPOSE_STATUS_GRANTED) return;
    if (document.getElementById('google-tag-manager') || document.querySelector('script[src*="googletagmanager.com/gtm.js?id=GTM-K2ZHS7DB"]')) return;
    window.gtag('consent', 'update', {analytics_storage: 'granted'});
    window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
    var tag = document.createElement('script');
    tag.id = 'google-tag-manager'; tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-K2ZHS7DB';
    document.head.appendChild(tag);
  }});
})();

