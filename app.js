const translations = {
  ar: {
    prototype:"نموذج تجريبي",workspace:"مساحة العمل الرقمية",title:"أنشئ هويتك الرقمية",subtitle:"كل ما تحتاجه للتعريف بنفسك والتواصل مع عملائك، في كارت واحد.",localDemo:"معاينة محلية تفاعلية",myCard:"كـارتي",leads:"العملاء المحتملون",analytics:"الإحصاءات",settings:"الإعدادات",stepOne:"الخطوة 01",editIdentity:"بيانات الهوية",editDescription:"أدخل بياناتك وشاهد التغييرات مباشرة في معاينة الكارت.",fullName:"الاسم الكامل",jobTitle:"المسمى الوظيفي",bio:"نبذة تعريفية",phone:"رقم الهاتف",email:"البريد الإلكتروني",whatsapp:"رابط أو رقم واتساب",website:"الموقع الإلكتروني",demoData:"هذه بيانات توضيحية فقط، ولا يتم إرسالها أو حفظها على خادم.",saveContact:"تنزيل جهة الاتصال",share:"مشاركة الكارت",stepTwo:"الخطوة 02",livePreview:"معاينة مباشرة",whatsappAction:"تواصل عبر واتساب",callAction:"اتصال مباشر",emailAction:"إرسال بريد إلكتروني",previewCaption:"تصميم متجاوب — يظهر بشكل مثالي على الهاتف",yourCardLink:"رابط كارتك",linkNote:"سيكون رابطاً عاماً ثابتاً بعد ربط المنصة بالخادم.",copyLink:"نسخ الرابط التجريبي",prototypeNote:"النموذج الحالي للواجهة والتفاعل فقط. إنشاء QR فعلي، الحسابات، الحفظ السحابي، ولوحات الإدارة ستُنفّذ في المراحل التالية.",footer:"هوية واحدة. طرق أكثر للتواصل.",copied:"تم نسخ الرابط التجريبي",copyFailed:"تعذر النسخ تلقائياً — انسخ الرابط من شريط العنوان",downloaded:"تم تجهيز ملف جهة الاتصال",shareFallback:"رابط المعاينة جاهز للمشاركة"
  },
  en: {
    prototype:"Interactive prototype",workspace:"DIGITAL WORKSPACE",title:"Build your digital identity",subtitle:"Everything you need to introduce yourself and connect with clients — in one smart card.",localDemo:"Interactive local preview",myCard:"My Card",leads:"Leads",analytics:"Analytics",settings:"Settings",stepOne:"STEP 01",editIdentity:"Identity details",editDescription:"Enter your details and see your card update instantly.",fullName:"Full name",jobTitle:"Job title",bio:"Short introduction",phone:"Phone number",email:"Email address",whatsapp:"WhatsApp number",website:"Website",demoData:"Demo information only. Nothing is sent to or stored on a server.",saveContact:"Download contact",share:"Share card",stepTwo:"STEP 02",livePreview:"Live preview",whatsappAction:"Chat on WhatsApp",callAction:"Call directly",emailAction:"Send an email",previewCaption:"Responsive design — optimized for mobile screens",yourCardLink:"Your card link",linkNote:"A permanent public URL will be assigned when the platform backend is connected.",copyLink:"Copy demo link",prototypeNote:"This is an interactive UI prototype. Live QR generation, accounts, cloud storage and management dashboards will be implemented in upcoming milestones.",footer:"One identity. More ways to connect.",copied:"Demo link copied",copyFailed:"Copy unavailable — use the address bar",downloaded:"Contact file prepared",shareFallback:"Preview link is ready to share"
  }
};
let language = "ar";
const $ = (id) => document.getElementById(id);
const fields = ["fullName","jobTitle","bio","phone","email","whatsapp","website"];
function cleanPhone(value){return value.replace(/[^+\d]/g,"");}
function initials(name){return name.trim().split(/\s+/).slice(0,2).map(part=>Array.from(part)[0]||"").join("") || "ID";}
function updatePreview(){
  $("previewName").textContent = $("fullName").value.trim() || (language==="ar"?"اسمك هنا":"Your name");
  $("previewRole").textContent = $("jobTitle").value.trim() || (language==="ar"?"المسمى الوظيفي":"Your title");
  $("previewBio").textContent = $("bio").value.trim();
  $("profileInitials").textContent = initials($("fullName").value);
  const phone = cleanPhone($("phone").value);
  $("previewCall").href = phone ? "tel:"+phone : "#";
  const email = $("email").value.trim();
  $("previewEmail").href = email ? "mailto:"+email : "#";
  let wa = cleanPhone($("whatsapp").value);
  if(wa.startsWith("+")) wa=wa.slice(1);
  $("previewWhatsApp").href = wa ? "https://wa.me/"+wa : "#";
}
function showToast(message){
  const toast=$("toast");toast.textContent=message;toast.classList.add("show");
  clearTimeout(showToast.timer);showToast.timer=setTimeout(()=>toast.classList.remove("show"),2600);
}
function setLanguage(next){
  language=next;document.documentElement.lang=next;document.documentElement.dir=next==="ar"?"rtl":"ltr";
  document.querySelectorAll("[data-i18n]").forEach(el=>{const key=el.dataset.i18n;if(translations[next][key])el.textContent=translations[next][key];});
  $("languageToggle").textContent=next==="ar"?"EN":"عربي";
  updatePreview();
}
fields.forEach(id=>$(id).addEventListener("input",updatePreview));
$("languageToggle").addEventListener("click",()=>setLanguage(language==="ar"?"en":"ar"));
$("downloadVcard").addEventListener("click",()=>{
  const name=$("fullName").value.trim()||"Smart Card Contact";
  const phone=cleanPhone($("phone").value);
  const email=$("email").value.trim();
  const title=$("jobTitle").value.trim();
  const note=$("bio").value.trim();
  const vcard=["BEGIN:VCARD","VERSION:3.0","FN:"+name,"TITLE:"+title,"TEL;TYPE=CELL:"+phone,"EMAIL:"+email,"NOTE:"+note,"END:VCARD"].join("\r\n");
  const blob=new Blob([vcard],{type:"text/vcard;charset=utf-8"});
  const url=URL.createObjectURL(blob);const link=document.createElement("a");link.href=url;link.download="bizmindmakers-contact.vcf";document.body.appendChild(link);link.click();link.remove();URL.revokeObjectURL(url);
  showToast(translations[language].downloaded);
});
$("copyLink").addEventListener("click",async()=>{
  try{await navigator.clipboard.writeText(location.href);showToast(translations[language].copied);}
  catch{showToast(translations[language].copyFailed);}
});
$("shareCard").addEventListener("click",async()=>{
  const payload={title:$("fullName").value||"BIZMINDMAKERS SMART CARD",text:$("jobTitle").value||"",url:location.href};
  if(navigator.share){try{await navigator.share(payload);}catch(error){if(error.name!=="AbortError")showToast(translations[language].shareFallback);}}
  else{try{await navigator.clipboard.writeText(location.href);showToast(translations[language].shareFallback);}catch{showToast(translations[language].copyFailed);}}
});
document.querySelectorAll("[data-toast]").forEach(button=>button.addEventListener("click",()=>showToast(button.dataset.toast)));
$("cardForm").addEventListener("submit",event=>event.preventDefault());
updatePreview();