'use strict';
const MENU='nexus_capture_selection';
const LOCAL='http://127.0.0.1:8784/';
chrome.runtime.onInstalled.addListener(()=>{
  chrome.contextMenus.create({id:MENU,title:'Markierung an NEXUS Review übergeben',contexts:['selection']},()=>{if(chrome.runtime.lastError) console.warn('Selection menu already exists or unavailable');});
});
chrome.action.onClicked.addListener(tab=>{
  if(chrome.sidePanel?.open&&Number.isInteger(tab.windowId)){
    chrome.sidePanel.open({windowId:tab.windowId}).catch(()=>chrome.tabs.create({url:chrome.runtime.getURL('sidepanel.html')}));
  }else chrome.tabs.create({url:chrome.runtime.getURL('sidepanel.html')});
});
function capture(info){
  if(info.menuItemId!==MENU||typeof info.selectionText!=='string'||!info.selectionText.trim())return null;
  let source=null;try{const u=new URL(info.pageUrl);if(['http:','https:'].includes(u.protocol))source=u.origin+u.pathname}catch{}
  return {schema:'nexus-selection/1',id:crypto.randomUUID(),observed_at:new Date().toISOString(),source,content:info.selectionText.slice(0,16000),truncated:info.selectionText.length>16000,classification:'UNREVIEWED_USER_SELECTION',authority:'NOT_VERIFIED'};
}
let queue=Promise.resolve();
chrome.contextMenus.onClicked.addListener(info=>{const item=capture(info);if(!item)return;queue=queue.then(async()=>{const r=await chrome.storage.session.get('captures');const rows=Array.isArray(r.captures)?r.captures:[];if(rows.length>=20){console.warn('NEXUS capture limit reached; export before another browser session.');return}await chrome.storage.session.set({captures:[...rows,item]});}).catch(()=>console.warn('NEXUS capture could not be stored'));});
