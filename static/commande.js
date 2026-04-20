 const UNIT = 4000, DELIVERY = 1500;
    let qty = 1;

    function fmt(n) {
      // "4.000 F" — point séparateur milliers
      return n.toLocaleString('fr-FR').replace(/\u202f|\s/g, '.') + ' F';
    }

    function updateRecap() {
      const sub = UNIT * qty, total = sub + DELIVERY;
      document.getElementById('qty').textContent            = qty;
      document.getElementById('recap-qty').textContent      = String(qty).padStart(2,'0');
      document.getElementById('recap-subtotal').textContent = fmt(sub);
      document.getElementById('recap-total').textContent    = fmt(total);
    }

    document.getElementById('plus').addEventListener('click',  () => { qty++;           updateRecap(); });
    document.getElementById('minus').addEventListener('click', () => { if(qty>1) qty--; updateRecap(); });

    document.getElementById('submitBtn').addEventListener('click', () => {
      const commune = document.getElementById('commune').value;
      const contact = document.getElementById('contact').value.trim();
      let ok = true;

      if (!commune) {
        ok = false;
        const el = document.getElementById('commune');
        el.style.borderColor = 'var(--red)';
        el.classList.add('shake');
        setTimeout(() => { el.classList.remove('shake'); el.style.borderColor=''; }, 400);
      }
      if (!contact) {
        ok = false;
        const el = document.getElementById('contact');
        el.style.borderColor = 'var(--red)';
        el.classList.add('shake');
        setTimeout(() => { el.classList.remove('shake'); el.style.borderColor=''; }, 400);
      }
      if (!ok) return;

      const btn = document.getElementById('submitBtn');
      btn.innerHTML = `<i class="bi bi-check-lg" style="margin:0;font-size:16px;"></i><span>Commande envoyée !</span>`;
      btn.style.background = 'var(--green)';
      btn.style.borderColor = 'var(--green)';
      btn.disabled = true;
    });