chrome.runtime.onInstalled.addListener((details) => {
  console.log('简历RMS专家插件已安装');
  
  if (details.reason === 'install') {
    chrome.storage.local.set({
      version: '1.0.0',
      settings: {
        autoAnalyze: true,
        showPanel: true,
        keywords: {
          automotive: ['汽车', '整车', '新能源', 'EV', '动力电池', '自动驾驶', 'ADAS', '智能座舱', '车联网', 'OTA'],
          consumerElectronics: ['消费电子', '智能手机', 'IoT', '智能家居', '智能穿戴', 'VR/AR', '芯片']
        }
      }
    });
  }
});

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getSettings') {
    chrome.storage.local.get('settings', (result) => {
      sendResponse(result.settings || {});
    });
    return true;
  } else if (request.action === 'saveSettings') {
    chrome.storage.local.set({ settings: request.data }, () => {
      sendResponse({ success: true });
    });
    return true;
  }
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab.url) {
    const resumeDomains = ['liepin.com', 'zhipin.com', '51job.com', 'boss直聘', '智联招聘', '猎聘'];
    const isResumeSite = resumeDomains.some(domain => tab.url.includes(domain));
    
    if (isResumeSite) {
      chrome.action.setBadgeText({ tabId, text: 'RMS' });
      chrome.action.setBadgeBackgroundColor({ tabId, color: '#667eea' });
    } else {
      chrome.action.setBadgeText({ tabId, text: '' });
    }
  }
});