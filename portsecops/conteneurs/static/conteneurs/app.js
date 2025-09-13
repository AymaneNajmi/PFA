// Frontend helpers: small client-side validation and safe text insertion
function escapeHtml(str){
  return String(str).replace(/[&<>"]+/g, function(s){
    return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[s];
  });
}

document.addEventListener('DOMContentLoaded', function(){
  // Enhance forms: simple client-side validation for conteneur form
  const form = document.querySelector('form');
  if(form){
    form.addEventListener('submit', function(e){
      const num = form.querySelector('[name=numero_conteneur]');
      if(num && num.value.trim().length===0){
        e.preventDefault();
        alert('Le numéro de conteneur est requis (client).');
        num.focus();
      }
    });
  }
  // show/hide password on auth forms
  document.querySelectorAll('input[type=password]').forEach(function(pw){
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Afficher';
    btn.style.marginLeft = '8px';
    pw.parentNode.appendChild(btn);
    btn.addEventListener('click', function(){
      if(pw.type === 'password'){ pw.type = 'text'; btn.textContent='Cacher'; }
      else { pw.type = 'password'; btn.textContent='Afficher'; }
    });
  });

  // password strength hint
  const pwd = document.querySelector('input[name=password1]');
  if(pwd){
    const hint = document.createElement('div'); hint.style.fontSize='13px'; hint.style.color='#6b7280'; pwd.parentNode.appendChild(hint);
    pwd.addEventListener('input', function(){
      const v = pwd.value || '';
      let score = 0;
      if(v.length >= 8) score++;
      if(/[A-Z]/.test(v)) score++;
      if(/[0-9]/.test(v)) score++;
      if(/[^A-Za-z0-9]/.test(v)) score++;
      const labels = ['Très faible','Faible','Moyen','Fort','Très fort'];
      hint.textContent = 'Force du mot de passe : ' + labels[score];
    });
  }

  // placeholder: audit hook for sensitive actions (can be extended to call backend endpoint)
  window.auditAction = function(action, details){
    console.log('AUDIT', action, details);
    // Example: POST /audit/ — left as exercise for authenticated endpoint implementation
  };

  // small mobile menu toggle
  const nav = document.querySelector('.main-nav');
  if(nav){
    const btn = document.createElement('button'); btn.className='nav-toggle'; btn.textContent='☰';
    btn.style.marginLeft='12px';
    btn.addEventListener('click', ()=>{ nav.classList.toggle('open'); });
    document.querySelector('.nav-row .brand').after(btn);
  }
});
