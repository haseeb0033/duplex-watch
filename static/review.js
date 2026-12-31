const rows = JSON.parse(document.querySelector('#records').textContent);
const choices = Array.from(document.querySelectorAll('select'));
const save = document.querySelector('#export');
const modal = document.querySelector('dialog');
for (const image of document.querySelectorAll('figure img')) {
  image.onclick = () => {
    modal.querySelector('img').src = image.src;
    modal.showModal();
  };
  image.onkeydown = event => { if (event.key === 'Enter') image.click(); };
}
modal.onclick = () => modal.close();
function update() {
  const count = choices.filter(el => el.value).length;
  document.querySelector('#count').textContent = count + ' checked';
  save.disabled = count !== rows.length;
}
choices.forEach(choice => choice.onchange = update);
update();
save.onclick = () => {
  const report = rows.map((row, i) => ({...row, decision: choices[i].value}));
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type:'application/json'}));
  link.download = 'page-review.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
};
