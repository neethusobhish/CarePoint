const sidebar=document.getElementById('sidebar');
document.getElementById('menuToggle').addEventListener('click',()=>sidebar.classList.toggle('open'));
document.addEventListener('click',e=>{if(sidebar.classList.contains('open')&&!sidebar.contains(e.target)&&!e.target.closest('#menuToggle'))sidebar.classList.remove('open')});
document.getElementById('today').textContent=new Date().toLocaleDateString(undefined,{weekday:'short',day:'numeric',month:'short',year:'numeric'});
const titleMap={overview:'Admin Dashboard',staff:'Staff Management',patients:'Patients',appointments:'Appointments',specialities:'Specialities',reports:'Reports',settings:'Settings'};
function openSection(id){document.querySelectorAll('.view').forEach(v=>v.classList.toggle('active',v.id===id));document.querySelectorAll('.nav-link').forEach(a=>a.classList.toggle('active',a.dataset.section===id));document.getElementById('pageTitle').textContent=titleMap[id]||'Admin Dashboard';sidebar.classList.remove('open');window.scrollTo({top:0,behavior:'smooth'});}
document.querySelectorAll('.nav-link').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();openSection(a.dataset.section)}));
document.querySelectorAll('[data-section-link]').forEach(b=>b.addEventListener('click',()=>openSection(b.dataset.sectionLink)));
let toastTimer;function showToast(message){const t=document.getElementById('toast');t.textContent=message;t.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.remove('show'),2400)}
document.querySelectorAll('[data-toast]').forEach(b=>b.addEventListener('click',()=>showToast(b.dataset.toast)));
document.querySelectorAll('[data-filter]').forEach(input=>input.addEventListener('input',()=>{const table=document.getElementById(input.dataset.filter);const q=input.value.toLowerCase();table.querySelectorAll('tbody tr').forEach(row=>row.style.display=row.innerText.toLowerCase().includes(q)?'':'none')}));
