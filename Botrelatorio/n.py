"""
Robô HMBets - VERSÃO COMPLETA
Processa TODOS os clientes e gera relatório
"""

import os
import time
import logging
import pyperclip
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

# ===================== CONFIG =====================

HMBETS_URL = "https://hmbets-sis.cti.bet/relatoriogeralv2"
HMBETS_LOGIN = "raul"
HMBETS_SENHA = "raul@hmbets"

TEMPO_ESCANEAR_QR = 20
TEMPO_ENTRE_MENSAGENS = 6
TEMPO_CARREGAR_PAGINA = 3

# ===================== LOG =====================

class Logger:
    def __init__(self):
        os.makedirs("logs", exist_ok=True)
        os.makedirs("mensagens_copiadas", exist_ok=True)
        os.makedirs("relatorios", exist_ok=True)
        log_file = f"logs/completo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler(log_file, encoding="utf-8"),
                logging.StreamHandler()
            ],
        )
        self.logger = logging.getLogger("robo_hmbets")

    def info(self, msg): 
        print(f"[INFO] {msg}")
        self.logger.info(msg)

    def ok(self, msg):
        print(f"[OK] {msg}")
        self.logger.info(f"OK: {msg}")

    def warn(self, msg):
        print(f"[WARN] {msg}")
        self.logger.warning(msg)

    def error(self, msg):
        print(f"[ERROR] {msg}")
        self.logger.error(msg)

logger = Logger()

# ===================== SCRAPER HMBETS =====================

class HMBetsScraper:
    def __init__(self):
        self.driver = None

    def iniciar_navegador(self):
        try:
            options = Options()
            options.add_argument("--start-maximized")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)

            logger.ok("Navegador iniciado")
            return True
        except Exception as e:
            logger.error(f"Erro ao iniciar navegador: {e}")
            return False

    def fazer_login(self):
        try:
            logger.info(f"Acessando {HMBETS_URL}")
            self.driver.get(HMBETS_URL)
            time.sleep(TEMPO_CARREGAR_PAGINA)

            # Campo usuario
            try:
                username = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "username"))
                )
            except:
                try:
                    username = self.driver.find_element(By.ID, "username")
                except:
                    username = self.driver.find_element(By.CSS_SELECTOR, "input[type='text']")

            # Campo senha
            try:
                password = self.driver.find_element(By.NAME, "password")
            except:
                try:
                    password = self.driver.find_element(By.ID, "password")
                except:
                    password = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")

            logger.info("Preenchendo credenciais...")
            username.clear()
            username.send_keys(HMBETS_LOGIN)
            password.clear()
            password.send_keys(HMBETS_SENHA)

            # Botao entrar
            try:
                self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            except:
                try:
                    self.driver.find_element(By.XPATH, "//button[contains(text(),'Entrar')]").click()
                except:
                    password.send_keys(Keys.RETURN)

            time.sleep(TEMPO_CARREGAR_PAGINA)
            logger.ok("Login realizado")

            return True

        except Exception as e:
            logger.error(f"Erro no login: {e}")
            return False

    def extrair_mensagens(self):
        try:
            logger.info("Extraindo mensagens de TODOS os clientes...")
            time.sleep(TEMPO_CARREGAR_PAGINA)

            # Procura todas as linhas (tr) da tabela
            linhas = self.driver.find_elements(By.XPATH, "//tr[.//button[@title]]")
            
            logger.info(f"Encontradas {len(linhas)} linhas no total")

            if len(linhas) == 0:
                logger.warn("Nenhuma linha encontrada.")
                return []

            grupos_mensagens = []
            
            for idx, linha in enumerate(linhas, 1):
                try:
                    # Pega todos os botões da linha
                    botoes = linha.find_elements(By.XPATH, ".//button[@title]")
                    
                    if len(botoes) < 2:
                        continue
                    
                    # O SEGUNDO botão é "Enviar via WhatsApp"
                    botao_whatsapp = botoes[1]
                    
                    # Verifica se é realmente o botão de WhatsApp
                    title = botao_whatsapp.get_attribute("title")
                    if "whatsapp" not in title.lower():
                        continue

                    # Pega o nome do cliente
                    nome_original = f"Cliente {idx}"
                    nome_arquivo = f"Cliente_{idx}"
                    
                    try:
                        tds = linha.find_elements(By.TAG_NAME, "td")
                        for td in tds:
                            texto = td.text.strip()
                            if texto and len(texto) > 3 and len(texto) < 100 and not texto.isdigit():
                                nome_original = texto.split('\n')[0]
                                nome_arquivo = "".join(c for c in nome_original if c.isalnum() or c in (' ', '-', '_')).strip()
                                nome_arquivo = nome_arquivo.replace(' ', '_')
                                break
                    except:
                        pass

                    logger.info(f"[{idx}/{len(linhas)}] Processando: {nome_original}")
                    
                    # Scroll até o botão
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao_whatsapp)
                    time.sleep(0.5)

                    # Limpa clipboard antes
                    pyperclip.copy("")
                    time.sleep(0.2)

                    # Clica no botão WhatsApp
                    try:
                        botao_whatsapp.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", botao_whatsapp)

                    time.sleep(2)

                    # Procura botão "Copiar"
                    botao_copiar = None
                    seletores_copiar = [
                        "//button[contains(text(), 'Copiar Mensagem')]",
                        "//button[contains(text(), 'Copiar')]",
                        "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'copiar mensagem')]",
                        "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'copiar')]",
                    ]
                    
                    for sel in seletores_copiar:
                        try:
                            botao_copiar = WebDriverWait(self.driver, 3).until(
                                EC.element_to_be_clickable((By.XPATH, sel))
                            )
                            if botao_copiar and botao_copiar.is_displayed():
                                break
                        except:
                            continue
                    
                    if botao_copiar:
                        # Clica no botão copiar
                        try:
                            botao_copiar.click()
                        except:
                            self.driver.execute_script("arguments[0].click();", botao_copiar)
                        
                        time.sleep(1)
                        
                        # Pega o texto copiado
                        mensagem = pyperclip.paste()
                        
                        if mensagem and len(mensagem) > 10:
                            # Salva em arquivo .txt (backup)
                            nome_arquivo_txt = f"mensagens_copiadas/{nome_arquivo}.txt"
                            with open(nome_arquivo_txt, "w", encoding="utf-8") as f:
                                f.write(f"Cliente: {nome_original}\n")
                                f.write(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                                f.write("="*50 + "\n\n")
                                f.write(mensagem)
                            
                            # Adiciona à lista
                            grupos_mensagens.append({
                                "nome": nome_original,
                                "mensagem": mensagem,
                                "numero": idx
                            })
                            
                            logger.ok(f"Mensagem extraida: {nome_original} ({len(mensagem)} caracteres)")
                        else:
                            logger.warn(f"Clipboard vazio para: {nome_original}")
                    else:
                        logger.warn(f"Botao 'Copiar' nao encontrado para: {nome_original}")
                    
                    # Fecha o modal (ESC)
                    try:
                        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                    except:
                        pass
                    
                    time.sleep(0.8)

                except Exception as e:
                    logger.error(f"Erro ao processar linha {idx}: {e}")
                    try:
                        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                    except:
                        pass
                    continue

            logger.ok(f"Total de mensagens extraidas: {len(grupos_mensagens)}")
            return grupos_mensagens

        except Exception as e:
            logger.error(f"Erro ao extrair mensagens: {e}")
            return []

    def fechar(self):
        try:
            if self.driver:
                self.driver.quit()
                logger.info("Navegador fechado")
        except:
            pass

# ===================== WHATSAPP SENDER =====================

class WhatsAppSender:
    def __init__(self):
        self.driver = None

    def iniciar(self):
        try:
            # Cria diretório para perfil do WhatsApp
            profile_dir = os.path.abspath("whatsapp_profile")
            os.makedirs(profile_dir, exist_ok=True)

            options = Options()
            options.add_argument("--start-maximized")
            options.add_argument(f"--user-data-dir={profile_dir}")
            options.add_argument("--profile-directory=Default")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)

            logger.info("Abrindo WhatsApp Web...")
            self.driver.get("https://web.whatsapp.com")
            
            print("\n" + "="*60)
            print("ESCANEIE O QR CODE DO WHATSAPP WEB AGORA!")
            print(f"Aguardando {TEMPO_ESCANEAR_QR} segundos...")
            print("="*60 + "\n")
            
            time.sleep(TEMPO_ESCANEAR_QR)

            # Tenta detectar se está logado
            seletores_logado = [
                "div[contenteditable='true']",
                "div[data-tab='3']",
                "span[data-icon='search']",
                "div[aria-label='Lista de conversas']",
                "#side"
            ]
            
            logado = False
            for seletor in seletores_logado:
                try:
                    elemento = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, seletor))
                    )
                    if elemento:
                        logado = True
                        logger.ok(f"WhatsApp Web conectado")
                        break
                except:
                    continue
            
            if not logado:
                logger.error("Nao foi possivel detectar login no WhatsApp Web")
                time.sleep(3)
            
            return True

        except Exception as e:
            logger.error(f"Erro ao iniciar WhatsApp: {e}")
            return False

    def enviar_para_grupo(self, nome_grupo, mensagem, numero, total):
        try:
            logger.info(f"[{numero}/{total}] Buscando grupo: {nome_grupo}")
            time.sleep(3)

            # Tenta encontrar a caixa de busca
            search_box = None
            seletores_busca = [
                "div[contenteditable='true'][data-tab='3']",
                "div[title='Caixa de texto de pesquisa']",
                "div[role='textbox'][data-tab='3']"
            ]
            
            for seletor in seletores_busca:
                try:
                    search_box = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, seletor))
                    )
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                logger.error("Caixa de busca nao encontrada")
                return False

            search_box.click()
            time.sleep(1.5)

            # Limpa busca anterior
            for _ in range(3):
                search_box.send_keys(Keys.CONTROL + "a")
                time.sleep(0.3)
                search_box.send_keys(Keys.BACKSPACE)
                time.sleep(0.3)

            # Digita o nome do grupo
            search_box.send_keys(nome_grupo)
            time.sleep(5)

            # Tenta encontrar e clicar no grupo
            grupo_encontrado = False
            
            try:
                primeiro = WebDriverWait(self.driver, 8).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='listitem']"))
                )
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", primeiro)
                time.sleep(1)
                try:
                    primeiro.click()
                except:
                    self.driver.execute_script("arguments[0].click();", primeiro)
                time.sleep(4)
                grupo_encontrado = True
            except:
                pass
            
            if not grupo_encontrado:
                try:
                    search_box.send_keys(Keys.ENTER)
                    time.sleep(4)
                    grupo_encontrado = True
                except:
                    pass
            
            if not grupo_encontrado:
                logger.error(f"Grupo NAO encontrado: {nome_grupo}")
                return False

            time.sleep(4)

            # Procura caixa de mensagem
            message_box = None
            seletores_msg = [
                "div[contenteditable='true'][data-tab='10']",
                "div[title='Mensagem']",
                "div[role='textbox'][data-tab='10']",
                "div[contenteditable='true'][data-lexical-editor='true']",
                "div[contenteditable='true'][spellcheck='true']"
            ]
            
            for seletor in seletores_msg:
                try:
                    message_box = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, seletor))
                    )
                    if message_box:
                        break
                except:
                    continue
            
            if not message_box:
                try:
                    message_box = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
                except:
                    logger.error("Caixa de mensagem nao encontrada")
                    return False

            # Clica na caixa
            try:
                message_box.click()
            except:
                self.driver.execute_script("arguments[0].click();", message_box)
            
            time.sleep(2)

            # CTRL+V
            pyperclip.copy(mensagem)
            time.sleep(0.5)
            
            message_box.send_keys(Keys.CONTROL + "v")
            time.sleep(2)
            
            # Envia
            time.sleep(2)
            message_box.send_keys(Keys.ENTER)
            time.sleep(TEMPO_ENTRE_MENSAGENS)
            
            logger.ok(f"[{numero}/{total}] Mensagem ENVIADA para: {nome_grupo}")
            return True

        except Exception as e:
            logger.error(f"Erro ao enviar para {nome_grupo}: {e}")
            return False

    def enviar_multiplos(self, grupos_mensagens):
        enviados = []
        nao_encontrados = []
        total = len(grupos_mensagens)
        
        print("\n" + "="*60)
        print(f"INICIANDO ENVIO PARA {total} GRUPOS")
        print("="*60 + "\n")
        
        for idx, item in enumerate(grupos_mensagens, 1):
            print(f"\n{'='*60}")
            print(f"PROGRESSO: {idx}/{total}")
            print(f"GRUPO: {item['nome']}")
            print(f"{'='*60}\n")
            
            if self.enviar_para_grupo(item["nome"], item["mensagem"], idx, total):
                enviados.append(item["nome"])
            else:
                nao_encontrados.append(item["nome"])
        
        # Gera relatório completo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        relatorio_path = f"relatorios/relatorio_completo_{timestamp}.txt"
        
        with open(relatorio_path, "w", encoding="utf-8") as f:
            f.write("="*60 + "\n")
            f.write("RELATORIO COMPLETO - ROBO HMBETS\n")
            f.write(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*60 + "\n\n")
            f.write(f"TOTAL PROCESSADO: {total}\n")
            f.write(f"ENVIADOS: {len(enviados)}\n")
            f.write(f"NAO ENCONTRADOS: {len(nao_encontrados)}\n\n")
            
            if enviados:
                f.write("="*60 + "\n")
                f.write("GRUPOS QUE RECEBERAM A MENSAGEM:\n")
                f.write("="*60 + "\n")
                for nome in enviados:
                    f.write(f"  - {nome}\n")
                f.write("\n")
            
            if nao_encontrados:
                f.write("="*60 + "\n")
                f.write("GRUPOS NAO ENCONTRADOS NO WHATSAPP:\n")
                f.write("="*60 + "\n")
                for nome in nao_encontrados:
                    f.write(f"  - {nome}\n")
        
        # Gera arquivo separado só com não encontrados
        if nao_encontrados:
            nao_encontrados_path = f"relatorios/NAO_ENCONTRADOS_{timestamp}.txt"
            with open(nao_encontrados_path, "w", encoding="utf-8") as f:
                f.write("="*60 + "\n")
                f.write("GRUPOS NAO ENCONTRADOS NO WHATSAPP\n")
                f.write(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*60 + "\n\n")
                f.write(f"Total: {len(nao_encontrados)}\n\n")
                for nome in nao_encontrados:
                    f.write(f"- {nome}\n")
            
            logger.ok(f"Arquivo de nao encontrados salvo: {nao_encontrados_path}")
        
        # Exibe resumo no console
        print("\n" + "="*60)
        print("RESULTADO FINAL")
        print("="*60)
        print(f"Total processado: {total}")
        print(f"Enviados: {len(enviados)}")
        print(f"Nao encontrados: {len(nao_encontrados)}")
        print("="*60)
        
        if nao_encontrados:
            print("\nGRUPOS NAO ENCONTRADOS:")
            for nome in nao_encontrados:
                print(f"  - {nome}")
            print("="*60)
        
        print(f"\nRelatorio completo salvo em: {relatorio_path}")
        if nao_encontrados:
            print(f"Lista de nao encontrados: {nao_encontrados_path}")
        print("="*60 + "\n")
        
        return enviados, nao_encontrados

    def fechar(self):
        try:
            if self.driver:
                self.driver.quit()
                logger.info("WhatsApp fechado")
        except:
            pass

# ===================== EXECUCAO =====================

def executar_completo():
    print("="*60)
    print("ROBO HMBETS - VERSAO COMPLETA")
    print("Processando TODOS os clientes")
    print("="*60)
    print()
    
    logger.info("INICIO DO PROCESSAMENTO COMPLETO")

    # ETAPA 1: Extrair mensagens de TODOS
    scraper = HMBetsScraper()
    
    if not scraper.iniciar_navegador():
        return

    if not scraper.fazer_login():
        scraper.fechar()
        return

    grupos_mensagens = scraper.extrair_mensagens()
    scraper.fechar()

    if not grupos_mensagens:
        logger.error("Nenhuma mensagem extraida.")
        return

    # Preview
    print("\n" + "="*60)
    print(f"MENSAGENS EXTRAIDAS: {len(grupos_mensagens)}")
    print("="*60)
    for item in grupos_mensagens:
        print(f"  - {item['nome']}")
    print("="*60 + "\n")

    # ETAPA 2: Enviar para WhatsApp
    sender = WhatsAppSender()
    if not sender.iniciar():
        return

    enviados, nao_encontrados = sender.enviar_multiplos(grupos_mensagens)
    sender.fechar()

    logger.info("FIM DO PROCESSAMENTO COMPLETO")

if __name__ == "__main__":
    executar_completo()