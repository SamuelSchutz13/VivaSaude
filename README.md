# Viva Saúde

Aplicativo para Windows que organiza uma fila local com três guichês. A central e o painel de espera funcionam no mesmo computador. O painel pode ser movido para um segundo monitor.

## Abrir o aplicativo

Na instalação do Samuel, abra a pasta Documentos\GuichesSaude e dê dois cliques em **Viva Saúde.exe**. Mantenha o executável na pasta junto de logo.png e da pasta .qt. Use uma pasta com permissão de escrita.

O executável inclui o código compilado do aplicativo e depende do Python 3.13 de 64 bits do LibreOffice em Program Files\LibreOffice\program e do PySide6 local. O ZIP inclui os fontes e o executável. As bibliotecas, a fila e as preferências pessoais ficam fora do pacote.

## Instalar em outro computador

Extraia o ZIP em uma pasta própria. Com o LibreOffice e seu Python 3.13 instalados, execute Iniciar.bat uma vez para baixar o PySide6 Essentials 6.9.2 para .qt e abrir a central. Essa etapa precisa de internet. Nas próximas aberturas, use Viva Saúde.exe.

Também é possível usar o código-fonte com Python 3.13 de 64 bits e pip. Em uma cópia limpa, abra o PowerShell na pasta do projeto e execute

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PySide6-Essentials==6.9.2
.\.venv\Scripts\python.exe app.py
~~~

## Operar a fila

1. Clique no serviço para emitir uma senha. Cada botão mostra o número de pessoas aguardando naquele serviço.
2. Clique em **Chamar próxima senha**. A senha mais antiga da fila vai para o primeiro guichê livre, independentemente do serviço.
3. Use **Repetir chamada** para destacar a chamada atual novamente sem alterar a fila. O aviso sonoro respeita o controle de som.
4. Clique em **Finalizar** no guichê correto para liberá-lo. Com os três ocupados, a próxima chamada fica desabilitada.

| Serviço | Exemplos de senhas |
| --- | --- |
| Recepção | REP01, REP02 |
| Exames | EXA01, EXA02 |
| Farmácia | FAR01, FAR02 |

As sequências são independentes, continuam após fechar o programa e passam de 99 para 100. Senhas de serviços desativados permanecem disponíveis como “Senha anterior” até a conclusão.

## Painel e preferências

Abra **Painel de espera** e mova a janela para a tela desejada. Com o painel em foco, F11 alterna a tela cheia e Esc fecha o painel. Os botões de tema e som ficam na barra superior. A central salva as escolhas em preferencias.ini.

## Dados e manutenção

- O arquivo fila.db guarda senhas, serviços, guichês e a ordem de chamada. O aplicativo não solicita nomes ou documentos de pacientes.
- Para fazer uma cópia de segurança, feche a central e copie fila.db e preferencias.ini para um local protegido. Preserve esses arquivos ao atualizar.
- Se o aplicativo não abrir, consulte viva-erro.log, caso exista. Para diagnosticar problemas de dependências, execute Iniciar.bat e confira a mensagem na janela.
- A fila é local e segue a ordem de chegada. O aplicativo não faz classificação clínica de risco.

## Desenvolvimento

app.py contém a interface Qt. fila.py controla a emissão e o atendimento com SQLite. Viva.cs e desktop.py iniciam a versão compilada. compilar.ps1 cria o ícone e compila o executável com o compilador C# do .NET Framework 4. pacote.py incorpora os módulos Python compilados.

Para verificar a lógica e os controles com Qt simulado, execute na pasta do projeto

~~~powershell
python teste.py
python teste_controles.py
~~~

Para recompilar no ambiente original, feche o aplicativo e execute no PowerShell

~~~powershell
.\compilar.ps1
(Start-Process '.\Viva Saúde.exe' -ArgumentList '--check' -Wait -PassThru).ExitCode
~~~

O código de saída 0 indica que a verificação interna passou. Ela usa um banco em memória e não abre a interface. Para validar visualmente, abra a central, alterne os temas e confira o painel de espera.
