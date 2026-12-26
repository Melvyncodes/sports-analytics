import { summarize } from './model.mjs';

const form = document.querySelector('form');
const score = document.querySelector('#score');
const status = document.querySelector('#status');
const pct = value => (value * 100).toFixed(1) + '%';

function update(event) {
  event?.preventDefault();
  try {
    const { rate, pointsPerShot, low, high } = summarize(form.elements.first.valueAsNumber, form.elements.second.valueAsNumber);
    const delta = rate * 100 - 50;
    document.querySelector('#rate').textContent = pct(rate);
    document.querySelector('#points').textContent = pointsPerShot.toFixed(2);
    document.querySelector('#difference').textContent = (delta > 0 ? '+' : '') + delta.toFixed(1) + ' pp';
    document.querySelector('#interval').textContent = pct(low) + ' to ' + pct(high);
    Object.assign(document.querySelector('#window').style, { left: pct(low), width: pct(high - low) });
    document.querySelector('#observed').style.left = pct(rate);
    score.hidden = false;
    status.textContent = '';
    status.hidden = true;
  } catch (error) {
    score.hidden = true;
    status.textContent = error.message;
    status.hidden = false;
  }
}

for (const example of document.querySelectorAll('[data-shots]')) {
  example.addEventListener('click', () => {
    [form.elements.first.value, form.elements.second.value] = example.dataset.shots.split(',');
    update();
  });
}
form.addEventListener('submit', update);
update();

form.addEventListener('input',()=>{
 if(form.matches(':valid'))update();
 else{score.hidden=true;status.hidden=false;status.textContent='Enter whole shot counts and at least one attempt.';}
});
