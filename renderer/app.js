const strings = {
  en: {subtitle:"Controller and phone input",idle:"Ready",eyebrow:"INPUT DEVICES",title:"Control your desktop naturally",intro:"Use an XInput controller as a desktop mouse, or turn your phone into a touchpad over Wi-Fi or USB.",controllerTab:"Xbox controller",phoneTab:"Phone mouse",controllerNotStarted:"Controller monitoring is off",controllerStartHint:"Start monitoring to detect a connected controller.",startMonitoring:"Start monitoring",stopMonitoring:"Stop monitoring",liveInput:"LIVE INPUT",controllerStatus:"Controller status",controllerSlot:"Controller",leftStick:"Left stick",rightStick:"Right stick",triggers:"Triggers",desktopMapping:"DESKTOP MAPPING",controlMode:"Control mode",mappingOff:"Off",mappingOn:"On",mappingSafety:"Desktop control stays off until you turn it on.",autoEnable:"Enable when a controller connects",autoEnableHint:"Optional. The setting is saved on this computer.",enableControl:"Enable desktop control",disableControl:"Disable desktop control",hotkeyHint:"F8 toggles desktop control when monitoring is active.",profile:"Profile",save:"Save",saveAs:"Save as",import:"Import",export:"Export",delete:"Delete",responseTuning:"RESPONSE TUNING",stickSettings:"Stick settings",leftMode:"Left stick",rightMode:"Right stick",pointer:"Pointer",scroll:"Scroll",directionKeys:"Arrow keys",off:"Off",keyboardLayout:"Keyboard layout",pointerSpeed:"Pointer speed",scrollSpeed:"Scroll speed",deadzone:"Dead zone",responseCurve:"Response curve",triggerThreshold:"Trigger threshold",invertY:"Invert pointer Y axis",bindingEditor:"BINDING EDITOR",buttonMappings:"Button mappings",bindingHint:"Choose an action for each button. Hold controls to keep mapped keys or mouse buttons pressed.",haptics:"HAPTIC FEEDBACK",vibrationTest:"Vibration test",leftMotor:"Left motor",rightMotor:"Right motor",leftPulse:"Left pulse",rightPulse:"Right pulse",bothPulse:"Both pulse",stop:"Stop",cancel:"Cancel",rumbleReady:"Ready",phoneControl:"PHONE CONTROL",phoneMouseTitle:"Phone touchpad",phoneIntro:"Use a phone browser as a touchpad, mouse, and keyboard for this PC.",phoneOff:"Phone control is off",phoneOffHint:"Enable it only while you want to control the desktop.",enablePhone:"Enable phone mouse",disablePhone:"Stop phone mouse",phoneAddress:"Phone address",copyAddress:"Copy address",pairCode:"Pairing code",pairedDevices:"Paired devices",qrHint:"A QR code appears when phone control is enabled.",refreshCode:"Refresh code",resetPairing:"Reset pairing",openUsb:"Open on connected Android device",usbHint:"Requires USB debugging and an authorized Android device.",phoneGuide:"QUICK GUIDE",phoneGestures:"Phone gestures",oneFinger:"One finger",oneFingerHint:"Move the desktop pointer",twoFingers:"Two fingers",twoFingerHint:"Scroll vertically",mouseButtons:"Mouse buttons",mouseButtonsHint:"Left, middle, and right click",keyboard:"Keyboard",keyboardHint:"Arrow keys, page keys, and text input",shortcuts:"Shortcuts",shortcutsHint:"Copy, paste, select all, undo, and show desktop",security:"Local network access",securityHint:"A short-lived pairing code authorizes a phone. The control page is served only while phone mouse is enabled. Keep the code private and stop control when finished.",openBrowser:"Open phone page in this browser",footerText:"MechAbode Peripherals · Windows desktop input tools",noController:"No XInput controller detected",controllerConnected:"Controller connected",controllerUnavailable:"Controller input is unavailable",controllerError:"Controller error",enterProfile:"Enter a profile name",saved:"Saved",deleted:"Deleted",confirmDelete:"Delete this profile?",copied:"Address copied",pairReset:"Pairing has been reset",enabled:"Enabled",disabled:"Disabled",drift:"Test for stick drift",selectAction:"Select action",actionNone:"No action",actionLeft:"Left click",actionRight:"Right click",actionMiddle:"Middle click",wheelUp:"Scroll up",wheelDown:"Scroll down",speedCycle:"Cycle pointer speed",keyPrefix:"Key: ",comboPrefix:"Shortcut: ",unknown:"Unknown",noUsb:"No authorized Android device was found.",error:"Operation failed"},
  zh: {subtitle:"手柄与手机输入工具",idle:"就绪",eyebrow:"外设控制",title:"更自然地控制电脑",intro:"将 XInput 手柄用作桌面鼠标，或通过 Wi-Fi、USB 将手机变成触控板。",controllerTab:"Xbox 手柄",phoneTab:"手机鼠标",controllerNotStarted:"手柄监测未启动",controllerStartHint:"启动监测后自动检测已连接的手柄。",startMonitoring:"开始监测",stopMonitoring:"停止监测",liveInput:"实时输入",controllerStatus:"手柄状态",controllerSlot:"手柄",leftStick:"左摇杆",rightStick:"右摇杆",triggers:"扳机",desktopMapping:"桌面映射",controlMode:"控制模式",mappingOff:"关闭",mappingOn:"开启",mappingSafety:"默认关闭桌面控制，需要时再手动开启。",autoEnable:"连接手柄时自动启用",autoEnableHint:"可选设置，仅保存在本机。",enableControl:"启用桌面控制",disableControl:"关闭桌面控制",hotkeyHint:"监测运行时可按 F8 切换桌面控制。",profile:"配置",save:"保存",saveAs:"另存为",import:"导入",export:"导出",delete:"删除",responseTuning:"响应调整",stickSettings:"摇杆设置",leftMode:"左摇杆",rightMode:"右摇杆",pointer:"指针",scroll:"滚动",directionKeys:"方向键",off:"关闭",keyboardLayout:"键盘布局",pointerSpeed:"指针速度",scrollSpeed:"滚动速度",deadzone:"死区",responseCurve:"响应曲线",triggerThreshold:"扳机阈值",invertY:"反转指针 Y 轴",bindingEditor:"按键映射",buttonMappings:"按键映射",bindingHint:"为手柄按键选择操作。按住按键时可持续按住映射的键或鼠标键。",haptics:"触觉反馈",vibrationTest:"震动测试",leftMotor:"左马达",rightMotor:"右马达",leftPulse:"左侧震动",rightPulse:"右侧震动",bothPulse:"双侧震动",stop:"停止",cancel:"取消",rumbleReady:"就绪",phoneControl:"手机控制",phoneMouseTitle:"手机触控板",phoneIntro:"用手机浏览器为这台电脑提供触控板、鼠标和键盘输入。",phoneOff:"手机控制已关闭",phoneOffHint:"需要控制桌面时再启用。",enablePhone:"启用手机鼠标",disablePhone:"停止手机鼠标",phoneAddress:"手机访问地址",copyAddress:"复制地址",pairCode:"配对码",pairedDevices:"已配对设备",qrHint:"启用手机鼠标后显示二维码。",refreshCode:"刷新配对码",resetPairing:"重置配对",openUsb:"在已连接的 Android 设备上打开",usbHint:"需要启用 USB 调试并授权这台电脑。",phoneGuide:"快速指南",phoneGestures:"手机操作",oneFinger:"单指",oneFingerHint:"移动电脑指针",twoFingers:"双指",twoFingerHint:"上下滑动滚动页面",mouseButtons:"鼠标按键",mouseButtonsHint:"左键、中键和右键",keyboard:"键盘",keyboardHint:"方向键、翻页键和文本输入",shortcuts:"快捷键",shortcutsHint:"复制、粘贴、全选、撤销和显示桌面",security:"局域网访问",securityHint:"手机使用短时配对码授权。仅启用手机鼠标时提供控制页面。请勿分享配对码，使用完毕后关闭服务。",openBrowser:"在电脑浏览器打开手机页面",footerText:"美科博得外设 · Windows 桌面输入工具",noController:"未检测到 XInput 手柄",controllerConnected:"手柄已连接",controllerUnavailable:"手柄输入不可用",controllerError:"手柄错误",enterProfile:"输入配置名称",saved:"已保存",deleted:"已删除",confirmDelete:"删除此配置？",copied:"地址已复制",pairReset:"已重置配对",enabled:"已启用",disabled:"已关闭",drift:"检测摇杆漂移",selectAction:"选择操作",actionNone:"不执行操作",actionLeft:"鼠标左键",actionRight:"鼠标右键",actionMiddle:"鼠标中键",wheelUp:"向上滚动",wheelDown:"向下滚动",speedCycle:"切换指针速度",keyPrefix:"按键：",comboPrefix:"快捷键：",unknown:"未知",noUsb:"未发现已授权的 Android 设备。",error:"操作失败"}
};

const actionOptions = ["none", "mouse:left", "mouse:right", "mouse:middle", "wheel:up", "wheel:down", "wheel:left", "wheel:right", "speed:cycle", "combo:ctrl+c", "combo:ctrl+v", "combo:ctrl+a", "combo:ctrl+z", "combo:alt+tab", "combo:win+d", ...["esc","enter","space","tab","backspace","delete","insert","home","end","pageup","pagedown","up","down","left","right","shift","ctrl","alt","win",...Array.from({length:12},(_,i)=>`f${i+1}`),..."abcdefghijklmnopqrstuvwxyz",..."0123456789"].map(x=>`key:${x}`)];
let language = localStorage.getItem("mechabode-peripherals-language") || "zh";
let state = null;
let phoneState = null;
let toastTimer = 0;

const el = (id) => document.getElementById(id);
const t = (key) => strings[language][key] || strings.en[key] || key;
const safe = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
function toast(message, error=false) { const box=el("toast"); box.textContent=message; box.classList.toggle("error",error); box.classList.add("show"); clearTimeout(toastTimer); toastTimer=setTimeout(()=>box.classList.remove("show"),3200); }
function setLanguage(next) { language=next; localStorage.setItem("mechabode-peripherals-language",language); document.documentElement.lang=language==="zh"?"zh-CN":"en"; document.querySelectorAll("[data-i18n]").forEach(node=>node.textContent=t(node.dataset.i18n)); el("language-toggle").textContent=language==="zh"?"EN":"中文"; renderBindings(); if(state) renderState(state); }
function translateBackend(text) {
  if(!text) return "";
  const value=String(text);
  if(language==="zh") return value;
  const exact={
    "手柄桌面操控仅支持 Windows":"Controller desktop control is supported on Windows only.",
    "XInput 未就绪":"XInput is not ready.","当前控制器未连接":"The selected controller is not connected.",
    "当前 XInput 运行库不支持振动":"This XInput runtime does not support vibration.",
    "未知振动模式":"Unknown vibration mode.","找不到指定配置":"The selected profile was not found.",
    "请输入配置名称":"Enter a profile name.","此配置名称已存在":"A profile with that name already exists.",
    "默认配置不能删除":"The default profile cannot be deleted.","未知手柄按键":"Unknown controller button.",
    "无效的桌面动作":"Invalid desktop action.","请先连接手柄。":"Connect a controller first.",
    "XInput 未就绪":"XInput is not ready.","当前控制器未连接":"The selected controller is not connected.",
    "此浏览器尚未配对，请输入电脑端显示的配对码":"This browser is not paired. Enter the pairing code shown on the PC.",
    "配对码不正确":"The pairing code is incorrect.","手机设备凭据无效，请重新配对":"The saved phone credential is invalid. Pair again.",
    "手机鼠标已停止":"Phone mouse control has stopped.","鼠标按键无效":"Invalid mouse button.",
    "只有左键支持双击":"Only the left button supports double-click.","快捷键不可用":"Shortcut is not available.",
    "手机键盘按键不可用":"Phone keyboard key is not available.","请先在美科博得外设中启用手机鼠标":"Enable Phone mouse in MechAbode Peripherals first.",
    "配对码已失效，请在电脑端刷新手机鼠标配对码":"The pairing code has expired. Refresh it in the desktop app.",
    "配对码无效":"The pairing code is invalid.","手机鼠标操作无效":"Invalid phone mouse operation.",
    "手机鼠标事件批次无效":"Invalid phone mouse event batch.","鼠标输入值无效":"Invalid mouse input value.",
    "一次最多发送 1000 个字符":"A maximum of 1,000 characters can be sent at once.",
    "请输入要发送到电脑的文字":"Enter text to send to the PC.","配对码已失效":"The pairing code has expired.",
    "当前 XInput 运行库没有振动接口。":"This XInput runtime has no vibration interface.",
    "不支持此配置文件版本":"This profile file version is not supported.",
    "配置文件中没有有效配置":"The profile file contains no valid profiles.",
    "配置缺少按键映射表":"The profile is missing its button mapping table.",
    "配置文件中没有可导入的手柄配置":"No controller profile could be imported from this file."
  };
  if(exact[value])return exact[value];
  const map=[["请先点击“开始扫描手柄”。","Start controller monitoring first."],["尚未连接 XInput 手柄；连接后即可启用操控。","No XInput controller is connected."],["请先连接手柄。","Connect a controller first."],["将手柄平放后运行 3 秒检测。","Place the controller flat, then run the 3-second test."],["检测完成","Test complete"],["检测中","Testing"],["准备就绪","Ready"],["尚无输出动作","No output yet"],["手柄输入错误，已暂停：","Controller input error. Control paused: "]];
  for(const [a,b] of map) if(value.startsWith(a)) return b+value.slice(a.length);
  if(/[\u3400-\u9fff]/.test(value)) return "The operation failed. Check the device connection and try again.";
  return value;
}
function actionLabel(action) { if(action==="none")return t("actionNone"); if(action==="mouse:left")return t("actionLeft"); if(action==="mouse:right")return t("actionRight"); if(action==="mouse:middle")return t("actionMiddle"); if(action==="wheel:up")return t("wheelUp"); if(action==="wheel:down")return t("wheelDown"); if(action==="wheel:left")return language==="zh"?"向左滚动":"Scroll left"; if(action==="wheel:right")return language==="zh"?"向右滚动":"Scroll right"; if(action==="speed:cycle")return t("speedCycle"); if(action.startsWith("key:"))return t("keyPrefix")+action.slice(4).toUpperCase(); if(action.startsWith("combo:"))return t("comboPrefix")+action.slice(6).toUpperCase(); return action; }
function displayName(control) {
  if(language==="zh") return state.display_names?.[control]||control;
  const names={LT:"Left trigger (LT)",RT:"Right trigger (RT)",LB:"Left bumper (LB)",RB:"Right bumper (RB)",LS:"Left stick press",RS:"Right stick press",LS_UP:"Left stick ↑",LS_DOWN:"Left stick ↓",LS_LEFT:"Left stick ←",LS_RIGHT:"Left stick →",RS_UP:"Right stick ↑",RS_DOWN:"Right stick ↓",RS_LEFT:"Right stick ←",RS_RIGHT:"Right stick →",DPAD_UP:"D-pad ↑",DPAD_DOWN:"D-pad ↓",DPAD_LEFT:"D-pad ←",DPAD_RIGHT:"D-pad →",BACK:"View / Back",START:"Menu / Start"};
  return names[control]||control;
}
function renderBindings() {
  if(!state?.profile?.bindings) return;
  const list=el("binding-list");
  list.innerHTML=Object.entries(state.profile.bindings).map(([control,action])=>`<label class="binding-item"><b>${safe(displayName(control))}</b><select data-binding="${safe(control)}">${actionOptions.map(option=>`<option value="${safe(option)}" ${option===action?"selected":""}>${safe(actionLabel(option))}</option>`).join("")}</select></label>`).join("");
  list.querySelectorAll("select").forEach(select=>select.addEventListener("change",async()=>{try{state=await api("gamepad.binding",{control:select.dataset.binding,action:select.value});renderState(state);}catch(e){toast(e.message,true);}}));
}
function renderState(data) {
  state=data||{};
  const input=state.input;
  el("global-state").classList.toggle("active",Boolean(state.connected||state.enabled));
  el("global-state").querySelector("span").textContent=state.enabled?t("enabled"):state.connected?t("controllerConnected"):t("idle");
  el("gamepad-banner").classList.toggle("active",Boolean(state.connected));
  el("gamepad-title").textContent=state.connected?t("controllerConnected"):state.error?translateBackend(state.error):state.scanning&&state.available===false?t("controllerUnavailable"):!state.scanning?t("controllerNotStarted"):t("noController");
  el("gamepad-detail").textContent=state.scanning?(state.hotkey_available?t("hotkeyHint"):translateBackend(state.last_output||"")):t("controllerStartHint");
  el("gamepad-start").textContent=state.scanning?t("stopMonitoring"):t("startMonitoring");
  el("mapping-state").textContent=state.enabled?t("mappingOn"):t("mappingOff");
  el("mapping-toggle").textContent=state.enabled?t("disableControl"):t("enableControl");
  el("mapping-toggle").classList.toggle("danger",Boolean(state.enabled));
  el("auto-enable").checked=Boolean(state.auto_enable);
  el("gamepad-slot").value=String(state.slot||0);
  const names=state.profile_names||[]; const select=el("profile-select"); const selected=state.profile_name||names[0]||"";
  select.innerHTML=names.map(n=>`<option value="${safe(n)}" ${n===selected?"selected":""}>${safe(n==="默认"&&language==="en"?"Default":n)}</option>`).join("");
  if(state.profile) {
    document.querySelectorAll("[data-setting]").forEach(control=>{const key=control.dataset.setting; if(!(key in state.profile))return; control.type==="checkbox"?(control.checked=Boolean(state.profile[key])):(control.value=String(state.profile[key]));});
    el("sensitivity-value").textContent=String(state.profile.sensitivity??900); el("scroll-value").textContent=Number(state.profile.scroll_sensitivity??5).toFixed(1); el("deadzone-value").textContent=`${Math.round(Number(state.profile.deadzone??.16)*100)}%`; el("curve-value").textContent=Number(state.profile.curve??1.35).toFixed(2);
  }
  if(input?.axes){const l=input.axes.left,r=input.axes.right; el("left-axis").textContent=`X ${l.x.toFixed(2)} · Y ${l.y.toFixed(2)}`;el("right-axis").textContent=`X ${r.x.toFixed(2)} · Y ${r.y.toFixed(2)}`;}
  el("trigger-values").textContent=`LT ${input?.triggers?.left||0} · RT ${input?.triggers?.right||0}`;
  el("drift-status").textContent=translateBackend(state.drift_status||"");el("drift-test").disabled=!state.scanning||!state.connected;
  document.querySelectorAll("[data-button]").forEach(button=>button.classList.toggle("pressed",Boolean(input?.buttons?.includes(button.dataset.button))));
  for(const side of ["left","right"]) {const axis=input?.axes?.[side]; if(axis){const node=el(`stick-${side}`).querySelector("i");node.style.transform=`translate(${Math.max(-18,Math.min(18,axis.x*18))}px,${Math.max(-18,Math.min(18,-axis.y*18))}px)`;}}
  el("rumble-status").textContent=translateBackend(state.vibration_status||"准备就绪");
  el("hotkey-note").textContent=state.hotkey_available?t("hotkeyHint"):translateBackend(state.error||"")||t("hotkeyHint");
  if(state.scanning) el("activity-text").textContent=translateBackend(state.last_output||"");
  renderBindings();
}
function renderPhone(data) {
  phoneState=data||{};
  const active=Boolean(data.enabled&&data.running);
  el("phone-led").classList.toggle("active",active);
  el("phone-state-title").textContent=active?(language==="zh"?"手机鼠标已连接到电脑":"Phone mouse is ready"):t("phoneOff");
  el("phone-state-detail").textContent=active?`${data.ip||"127.0.0.1"}:${data.port}`:t("phoneOffHint");
  el("phone-toggle").textContent=active?t("disablePhone"):t("enablePhone");
  el("open-phone-page").disabled=!active;el("usb-open").disabled=!active;el("pair-refresh").disabled=!data.enabled;el("pair-reset").disabled=!data.enabled;el("phone-copy").disabled=!Boolean(data.wifi_url);
  const url=data.wifi_url?(data.pair_code?`${data.wifi_url}?pair=${encodeURIComponent(data.pair_code)}`:data.wifi_url):"";
  el("phone-url").value=url;el("pair-code").textContent=data.pair_code||"------";el("paired-count").textContent=String(data.paired_devices||0);
  const qr=el("phone-qr"); qr.innerHTML="";
  if(url&&typeof qrcode==="function") { try {const code=qrcode(0,"M");code.addData(url);code.make();const img=new Image();img.alt="Phone mouse pairing QR code";img.src=code.createDataURL(5,8);qr.appendChild(img);}catch{qr.textContent=t("qrHint");} } else qr.textContent=t("qrHint");
}
async function api(command,payload={}) { if(!window.peripherals)throw new Error("Desktop bridge is unavailable."); return window.peripherals.invoke(command,payload); }
async function loadPhone(){try{renderPhone(await api("mobile_mouse.state"));}catch(e){el("phone-message").textContent=e.message;}}
function activateTab(name){document.querySelectorAll(".tab").forEach(b=>{const active=b.dataset.tab===name;b.classList.toggle("active",active);b.setAttribute("aria-selected",String(active));});document.querySelectorAll(".module-panel").forEach(p=>p.classList.toggle("active",p.id===`panel-${name}`));if(name==="phone")loadPhone();}
document.addEventListener("DOMContentLoaded",async()=>{
  setLanguage(language);
  document.querySelectorAll(".tab").forEach(b=>b.addEventListener("click",()=>activateTab(b.dataset.tab)));
  el("language-toggle").addEventListener("click",()=>setLanguage(language==="zh"?"en":"zh"));
  el("gamepad-start").addEventListener("click",async()=>{try{if(state?.scanning){renderState(await api("gamepad.stop"));}else{await api("gamepad.activate");await api("gamepad.subscribe",{enabled:true});renderState(await api("gamepad.state"));}}catch(e){toast(translateBackend(e.message),true);}});
  el("mapping-toggle").addEventListener("click",async()=>{try{state=await api("gamepad.enabled",{enabled:!state?.enabled});renderState(state);}catch(e){toast(translateBackend(e.message),true);}});
  el("auto-enable").addEventListener("change",async e=>{try{renderState(await api("gamepad.auto_enable",{enabled:e.target.checked}));}catch(err){toast(translateBackend(err.message),true);}});
  el("gamepad-slot").addEventListener("change",async e=>{try{renderState(await api("gamepad.slot",{slot:Number(e.target.value)}));}catch(err){toast(err.message,true);}});
  document.querySelectorAll("[data-setting]").forEach(control=>control.addEventListener("change",async()=>{const key=control.dataset.setting;const val=control.type==="checkbox"?control.checked:control.value;try{renderState(await api("gamepad.settings",{values:{[key]:val}}));}catch(e){toast(translateBackend(e.message),true);}}));
  el("profile-select").addEventListener("change",async e=>{try{renderState(await api("gamepad.profile.select",{name:e.target.value}));}catch(err){toast(translateBackend(err.message),true);}});
  el("profile-save").addEventListener("click",async()=>{try{renderState(await api("gamepad.profile.save"));toast(t("saved"));}catch(e){toast(e.message,true);}});
  el("profile-save-as").addEventListener("click",async()=>{const name=await promptName(t("enterProfile"));if(!name)return;try{renderState(await api("gamepad.profile.save_as",{name}));toast(t("saved"));}catch(e){toast(translateBackend(e.message),true);}});
  el("profile-delete").addEventListener("click",async()=>{if(!await window.peripherals.confirm(t("confirmDelete")))return;try{renderState(await api("gamepad.profile.delete"));toast(t("deleted"));}catch(e){toast(translateBackend(e.message),true);}});
  el("profile-import").addEventListener("click",async()=>{const path=await window.peripherals.chooseOpen({filters:[{name:"MechAbode Peripherals profile",extensions:["json"]}]});if(!path)return;try{renderState(await api("gamepad.profile.import",{path}));toast(t("saved"));}catch(e){toast(e.message,true);}});
  el("profile-export").addEventListener("click",async()=>{const path=await window.peripherals.chooseSave({defaultPath:`${state?.profile_name||"profile"}.json`,filters:[{name:"JSON",extensions:["json"]}]});if(!path)return;try{await api("gamepad.profile.export",{path});toast(t("saved"));}catch(e){toast(e.message,true);}});
  el("binding-save").addEventListener("click",async()=>{try{renderState(await api("gamepad.profile.save"));toast(t("saved"));}catch(e){toast(e.message,true);}});
  el("drift-test").addEventListener("click",async()=>{try{renderState(await api("gamepad.drift.start"));}catch(e){toast(translateBackend(e.message),true);}});
  document.querySelectorAll("[data-rumble]").forEach(button=>button.addEventListener("click",async()=>{try{renderState(await api("gamepad.rumble",{mode:button.dataset.rumble,left:Number(el("rumble-left").value),right:Number(el("rumble-right").value)}));}catch(e){toast(translateBackend(e.message),true);}}));
  el("phone-toggle").addEventListener("click",async()=>{try{const active=Boolean(phoneState?.enabled&&phoneState?.running);const result=await api(active?"mobile_mouse.disable":"mobile_mouse.enable");renderPhone(result);el("phone-message").textContent="";}catch(e){el("phone-message").textContent=e.message;el("phone-message").classList.add("error");}});
  el("phone-copy").addEventListener("click",async()=>{if(!el("phone-url").value)return;await navigator.clipboard.writeText(el("phone-url").value);toast(t("copied"));});
  el("pair-refresh").addEventListener("click",async()=>{try{renderPhone(await api("mobile_mouse.refresh_pairing"));}catch(e){el("phone-message").textContent=e.message;}});
  el("pair-reset").addEventListener("click",async()=>{try{renderPhone(await api("mobile_mouse.unpair"));el("phone-message").textContent=t("pairReset");}catch(e){el("phone-message").textContent=e.message;}});
  el("usb-open").addEventListener("click",async()=>{try{renderPhone(await api("mobile_mouse.open_usb"));toast(t("openUsb"));}catch(e){el("phone-message").textContent=e.message;el("phone-message").classList.add("error");}});
  el("open-phone-page").addEventListener("click",async()=>{try{await window.peripherals.openExternal(el("phone-url").value||"http://127.0.0.1:8767/mouse");}catch(e){toast(e.message,true);}});
  el("name-dialog").addEventListener("close",()=>{});
  el("name-dialog").addEventListener("submit",e=>{e.preventDefault();el("name-dialog").close();});
  window.peripherals.onEvent((event,data)=>{if(event==="gamepad-state")renderState(data);});
  try {renderState(await api("gamepad.state"));} catch(e){toast(e.message,true);}
  if(window.peripherals) window.peripherals.onBackendError(error=>toast(error,true));
  setInterval(()=>{if(document.visibilityState==="visible"&&el("panel-phone").classList.contains("active"))loadPhone();},1800);
});

function promptName(label) {
  return new Promise(resolve=>{
    const dialog=el("name-dialog"),input=el("name-dialog-input"),accept=el("name-dialog-accept");
    el("name-dialog-title").textContent=label; input.value=""; input.placeholder=label;
    const finish=()=>{dialog.removeEventListener("close",onClose);resolve(dialog.returnValue==="ok"?input.value.trim():"");};
    const onClose=()=>finish(); dialog.addEventListener("close",onClose,{once:true});
    dialog.showModal(); requestAnimationFrame(()=>input.focus());
    accept.onclick=()=>{if(!input.value.trim())return;dialog.close("ok");};
  });
}
