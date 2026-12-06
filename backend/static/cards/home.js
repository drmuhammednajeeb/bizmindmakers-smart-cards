(()=> {
 const form=document.getElementById("homeForm"),message=document.getElementById("homeMessage"),tabs=[...document.querySelectorAll("[data-mode]")];
 let mode="register";
 const fields={name:document.getElementById("fullNameField"),workspace:document.getElementById("workspaceNameField"),submit:document.getElementById("homeSubmit")};
 const passwordInput=document.getElementById("homePassword"),passwordToggle=document.getElementById("togglePassword");
 const eyeOpen='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"></path><circle cx="12" cy="12" r="3"></circle></svg>';
 const eyeClosed='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m3 3 18 18M10.6 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a16 16 0 0 1-3.1 3.8M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7c1.4 0 2.7-.3 3.8-.8"></path><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"></path></svg>';
 passwordToggle.addEventListener("click",()=>{const visible=passwordInput.type==="password";passwordInput.type=visible?"text":"password";passwordToggle.setAttribute("aria-pressed",String(visible));const label=visible?"إخفاء كلمة المرور":"إظهار كلمة المرور";passwordToggle.setAttribute("aria-label",label);passwordToggle.title=label;passwordToggle.innerHTML=visible?eyeClosed:eyeOpen;});
 const text=(id,ar,en)=>document.getElementById(id).textContent=document.documentElement.lang==="ar"?ar:en;
 function setMode(next){mode=next;tabs.forEach(t=>t.classList.toggle("active",t.dataset.mode===mode));fields.name.hidden=mode!=="register";fields.workspace.hidden=mode!=="register";form.elements.full_name.required=mode==="register";form.elements.workspace_name.required=mode==="register";form.elements.password.autocomplete=mode==="register"?"new-password":"current-password";fields.submit.innerHTML=mode==="register"?'إنشاء حساب ومساحة عمل <span>←</span>':'تسجيل الدخول <span>←</span>';message.textContent="";}
 tabs.forEach(t=>t.addEventListener("click",()=>setMode(t.dataset.mode)));
 const cookie=()=>decodeURIComponent(document.cookie.split("; ").find(x=>x.startsWith("csrftoken="))?.split("=").slice(1).join("=")||"");
 form.addEventListener("submit",async e=>{e.preventDefault();message.textContent="جارٍ التحقق...";fields.submit.disabled=true;try{await fetch("/api/auth/csrf/",{credentials:"same-origin"});const data=new FormData(form),payload={email:data.get("email"),password:data.get("password")};if(mode==="register"){payload.full_name=data.get("full_name");payload.workspace_name=data.get("workspace_name");}
 const response=await fetch(mode==="register"?"/api/auth/register/":"/api/auth/login/",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","Accept":"application/json","X-CSRFToken":cookie()},body:JSON.stringify(payload)});const result=await response.json().catch(()=>({detail:"تعذر قراءة استجابة الخادم."}));if(!response.ok){const detail=result.detail||Object.values(result).flat().join(" ");throw new Error(detail||"تعذر إكمال الطلب.");}
 const workspace=(result.workspaces||[])[0];if(!workspace?.slug)throw new Error("تم التحقق من الحساب، لكن لم يتم العثور على مساحة عمل مرتبطة به. تواصل مع الدعم.");location.href="/workspace/"+encodeURIComponent(workspace.slug)+"/";
 }catch(error){message.textContent=error.message;}finally{fields.submit.disabled=false;}});
 setMode("register");
})();