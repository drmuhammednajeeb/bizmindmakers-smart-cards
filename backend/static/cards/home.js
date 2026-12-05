(()=> {
 const form=document.getElementById("homeForm"),message=document.getElementById("homeMessage"),tabs=[...document.querySelectorAll("[data-mode]")];
 let mode="register";
 const fields={name:document.getElementById("fullNameField"),workspace:document.getElementById("workspaceNameField"),submit:document.getElementById("homeSubmit")};
 const text=(id,ar,en)=>document.getElementById(id).textContent=document.documentElement.lang==="ar"?ar:en;
 function setMode(next){mode=next;tabs.forEach(t=>t.classList.toggle("active",t.dataset.mode===mode));fields.name.hidden=mode!=="register";fields.workspace.hidden=mode!=="register";form.elements.full_name.required=mode==="register";form.elements.workspace_name.required=mode==="register";form.elements.password.autocomplete=mode==="register"?"new-password":"current-password";fields.submit.innerHTML=mode==="register"?'إنشاء حساب ومساحة عمل <span>←</span>':'تسجيل الدخول <span>←</span>';message.textContent="";}
 tabs.forEach(t=>t.addEventListener("click",()=>setMode(t.dataset.mode)));
 document.getElementById("homeLang").addEventListener("click",()=>{const en=document.documentElement.lang!=="en";document.documentElement.lang=en?"en":"ar";document.documentElement.dir=en?"ltr":"rtl";document.getElementById("homeLang").textContent=en?"العربية":"English";document.querySelectorAll("[data-ar][data-en]").forEach(el=>el.textContent=el.dataset[en?"en":"ar"]);});
 const cookie=()=>decodeURIComponent(document.cookie.split("; ").find(x=>x.startsWith("csrftoken="))?.split("=").slice(1).join("=")||"");
 form.addEventListener("submit",async e=>{e.preventDefault();message.textContent="جارٍ التحقق...";fields.submit.disabled=true;try{await fetch("/api/auth/csrf/",{credentials:"same-origin"});const data=new FormData(form),payload={email:data.get("email"),password:data.get("password")};if(mode==="register"){payload.full_name=data.get("full_name");payload.workspace_name=data.get("workspace_name");}
 const response=await fetch(mode==="register"?"/api/auth/register/":"/api/auth/login/",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","Accept":"application/json","X-CSRFToken":cookie()},body:JSON.stringify(payload)});const result=await response.json().catch(()=>({detail:"تعذر قراءة استجابة الخادم."}));if(!response.ok){const detail=result.detail||Object.values(result).flat().join(" ");throw new Error(detail||"تعذر إكمال الطلب.");}
 const workspace=(result.workspaces||[])[0];if(!workspace?.slug)throw new Error("تم التحقق من الحساب، لكن لم يتم العثور على مساحة عمل مرتبطة به. تواصل مع الدعم.");location.href="/workspace/"+encodeURIComponent(workspace.slug)+"/";
 }catch(error){message.textContent=error.message;}finally{fields.submit.disabled=false;}});
 setMode("register");
})();