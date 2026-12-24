// RCEH · troca o formato mostrado na caixa "Como citar"
(function () {
  var MESES = ["jan.", "fev.", "mar.", "abr.", "maio", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."];

  // A ABNT pede a data em que a pessoa consultou a página.
  function dataDeAcesso(raiz) {
    var hoje = new Date();
    raiz.querySelectorAll(".rceh-citar-acesso").forEach(function (el) {
      el.textContent = " Acesso em: " + hoje.getDate() + " " + MESES[hoje.getMonth()] + " " + hoje.getFullYear() + ".";
      el.hidden = false;
    });
  }

  document.querySelectorAll(".rceh-citar").forEach(function (caixa) {
    var nome = caixa.querySelector(".rceh-citar-nome");
    var texto = caixa.querySelector(".rceh-citar-texto");
    var botoes = caixa.querySelectorAll("button[data-formato]");
    dataDeAcesso(caixa);

    botoes.forEach(function (botao) {
      botao.addEventListener("click", function () {
        var modelo = caixa.querySelector('template[data-formato="' + botao.dataset.formato + '"]');
        texto.replaceChildren(modelo.content.cloneNode(true));
        dataDeAcesso(caixa);
        nome.textContent = botao.textContent;
        botoes.forEach(function (b) { b.setAttribute("aria-pressed", String(b === botao)); });
      });
    });
  });
})();
