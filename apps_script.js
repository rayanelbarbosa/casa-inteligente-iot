/**
 * Google Apps Script — Sistema de Automação Residencial
 * Autor: Rayane Barbosa
 * Disciplina: IoT — UMC
 *
 * CONFIGURAÇÃO:
 * 1. Substitua SEU_SPREADSHEET_ID pelo ID da sua planilha Google Sheets
 *    (encontrado na URL: docs.google.com/spreadsheets/d/SEU_ID/edit)
 * 2. Substitua EMAIL_DO_DESTINATARIO pelo email que receberá os alertas
 * 3. Implante como Web App: Implantar → Nova implantação
 *    - Tipo: Aplicativo da Web
 *    - Executar como: Você
 *    - Acesso: Qualquer pessoa
 */

var SPREADSHEET_ID  = 'SEU_SPREADSHEET_ID_AQUI';
var EMAIL_DESTINO   = 'EMAIL_DO_DESTINATARIO_AQUI';
var NOME_REMETENTE  = 'SEU_NOME_AQUI';

function doPost(e) {
  var dados = JSON.parse(e.postData.contents);
  var planilha = SpreadsheetApp.openById(SPREADSHEET_ID);
  var aba = planilha.getSheets()[0];

  var agora = new Date().toLocaleString('pt-BR', {timeZone: 'America/Sao_Paulo'});
  aba.appendRow([agora, dados.alerta, dados.sensor, dados.valor]);

  MailApp.sendEmail({
    to: EMAIL_DESTINO,
    subject: '⚠️ Alerta Casa Inteligente — ' + dados.alerta,
    body: 'Olá,\n\n' +
          'O sistema de automação residencial detectou um alerta:\n\n' +
          '📋 Tipo: ' + dados.alerta + '\n' +
          '🔬 Sensor: ' + dados.sensor + '\n' +
          '📊 Valor: ' + dados.valor + '\n' +
          '🕐 Data/Hora: ' + agora + '\n\n' +
          'Este alerta foi registrado automaticamente pelo sistema IoT.\n\n' +
          'Atenciosamente,\n' +
          'Sistema Casa Inteligente — ' + NOME_REMETENTE
  });

  return ContentService.createTextOutput('OK');
}

/**
 * Função de teste — execute para autorizar permissões
 * antes de implantar como Web App
 */
function testar() {
  var planilha = SpreadsheetApp.openById(SPREADSHEET_ID);
  var aba = planilha.getSheets()[0];
  aba.appendRow(['TESTE', 'TEMP ALTA', 'DHT22', '36.5C']);
  Logger.log('Teste OK — planilha acessada com sucesso');
}
