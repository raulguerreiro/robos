import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import re
import threading
import time

class RoboApostasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Robô de Apostas - Extrator de Dados")
        self.root.geometry("600x550")
        self.root.resizable(False, False)
        
        # Configurar estilo
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Cores
        bg_color = "#2b2b2b"
        fg_color = "#ffffff"
        accent_color = "#4CAF50"
        
        self.root.configure(bg=bg_color)
        
        # Frame principal
        main_frame = tk.Frame(root, bg=bg_color, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = tk.Label(
            main_frame, 
            text="🤖 Raul Guerreiro - Extrator de Relatorio",
            font=("Arial", 18, "bold"),
            bg=bg_color,
            fg=accent_color
        )
        title_label.pack(pady=(0, 20))
        
        # Frame URL
        url_frame = tk.Frame(main_frame, bg=bg_color)
        url_frame.pack(fill=tk.X, pady=10)
        
        url_label = tk.Label(
            url_frame,
            text="🔗 Link da Página:",
            font=("Arial", 11, "bold"),
            bg=bg_color,
            fg=fg_color
        )
        url_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.url_entry = tk.Entry(
            url_frame,
            font=("Arial", 10),
            bg="#3c3c3c",
            fg=fg_color,
            insertbackground=fg_color,
            relief=tk.FLAT,
            bd=2
        )
        self.url_entry.pack(fill=tk.X, ipady=8)
        self.url_entry.insert(0, "https://cti.bet/l/b8b1097e-6126-4d05-8c36-6ac1ca042154")
        
        # Frame Data
        data_frame = tk.Frame(main_frame, bg=bg_color)
        data_frame.pack(fill=tk.X, pady=10)
        
        data_label = tk.Label(
            data_frame,
            text="📅 Data Limite:",
            font=("Arial", 11, "bold"),
            bg=bg_color,
            fg=fg_color
        )
        data_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.data_entry = tk.Entry(
            data_frame,
            font=("Arial", 10),
            bg="#3c3c3c",
            fg=fg_color,
            insertbackground=fg_color,
            relief=tk.FLAT,
            bd=2
        )
        self.data_entry.pack(fill=tk.X, ipady=8)
        self.data_entry.insert(0, "01/01/2025")
        
        data_hint = tk.Label(
            data_frame,
            text="Formato: DD/MM/AAAA (vai voltar até essa data)",
            font=("Arial", 8),
            bg=bg_color,
            fg="#888888"
        )
        data_hint.pack(anchor=tk.W, pady=(2, 0))
        
        # Frame Local de Salvamento
        save_frame = tk.Frame(main_frame, bg=bg_color)
        save_frame.pack(fill=tk.X, pady=10)
        
        save_label = tk.Label(
            save_frame,
            text="💾 Local de Salvamento:",
            font=("Arial", 11, "bold"),
            bg=bg_color,
            fg=fg_color
        )
        save_label.pack(anchor=tk.W, pady=(0, 5))
        
        save_input_frame = tk.Frame(save_frame, bg=bg_color)
        save_input_frame.pack(fill=tk.X)
        
        self.save_path = tk.StringVar(value="relatorio_apostas.xlsx")
        self.save_entry = tk.Entry(
            save_input_frame,
            textvariable=self.save_path,
            font=("Arial", 10),
            bg="#3c3c3c",
            fg=fg_color,
            insertbackground=fg_color,
            relief=tk.FLAT,
            bd=2
        )
        self.save_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        browse_btn = tk.Button(
            save_input_frame,
            text="📁",
            font=("Arial", 10),
            bg="#3c3c3c",
            fg=fg_color,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.escolher_local
        )
        browse_btn.pack(side=tk.LEFT, padx=(5, 0), ipady=5, ipadx=10)
        
        # Checkbox para mostrar navegador
        self.mostrar_navegador = tk.BooleanVar(value=True)
        check_navegador = tk.Checkbutton(
            main_frame,
            text="🌐 Mostrar navegador durante extração",
            variable=self.mostrar_navegador,
            font=("Arial", 9),
            bg=bg_color,
            fg=fg_color,
            selectcolor="#3c3c3c",
            activebackground=bg_color,
            activeforeground=fg_color
        )
        check_navegador.pack(anchor=tk.W, pady=(5, 0))
        
        # Botão Extrair
        self.extract_btn = tk.Button(
            main_frame,
            text="🚀 EXTRAIR DADOS",
            font=("Arial", 12, "bold"),
            bg=accent_color,
            fg="#ffffff",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.extrair_dados,
            activebackground="#45a049"
        )
        self.extract_btn.pack(pady=20, ipady=10, fill=tk.X)
        
        # Barra de progresso
        self.progress = ttk.Progressbar(
            main_frame,
            mode='indeterminate',
            length=300
        )
        self.progress.pack(pady=10, fill=tk.X)
        
        # Área de status
        status_frame = tk.Frame(main_frame, bg="#1e1e1e", relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        status_label = tk.Label(
            status_frame,
            text="📊 Status:",
            font=("Arial", 9, "bold"),
            bg="#1e1e1e",
            fg=fg_color,
            anchor=tk.W
        )
        status_label.pack(fill=tk.X, padx=5, pady=(5, 0))
        
        self.status_text = tk.Text(
            status_frame,
            height=8,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#00ff00",
            relief=tk.FLAT,
            state=tk.DISABLED
        )
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Rodapé
        footer = tk.Label(
            main_frame,
            text="v16.0 RESUMO DO TOPO | Extrai valores do cabeçalho da página",
            font=("Arial", 8),
            bg=bg_color,
            fg="#666666"
        )
        footer.pack(side=tk.BOTTOM, pady=(10, 0))
    
    def escolher_local(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialfile="relatorio_apostas.xlsx"
        )
        if filename:
            self.save_path.set(filename)
    
    def log_status(self, mensagem):
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {mensagem}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.root.update()
    
    def extrair_dados(self):
        url = self.url_entry.get().strip()
        data_limite = self.data_entry.get().strip()
        
        if not url:
            messagebox.showerror("Erro", "Por favor, insira um link válido!")
            return
        
        if not data_limite:
            messagebox.showerror("Erro", "Por favor, insira uma data!")
            return
        
        try:
            datetime.strptime(data_limite, "%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Erro", "Data inválida! Use o formato DD/MM/AAAA")
            return
        
        thread = threading.Thread(target=self.processar_dados, args=(url, data_limite))
        thread.daemon = True
        thread.start()
    
    def extrair_dados_completos(self, driver):
        """Extrai RESULTADO e LÍQUIDO do RESUMO DO TOPO da página"""
        try:
            html = driver.page_source
            
            # Extrair data do período
            data = None
            match_data = re.search(r'(\d{2}/\d{2}/\d{4}\s*-\s*\d{2}/\d{2}/\d{4})', html)
            if match_data:
                data = match_data.group(1)
                self.log_status(f"  📆 {data}")
            
            resultado = None
            liquido = None
            metodo_usado = None
            
            # MÉTODO 1: Procurar pela PRIMEIRA tabela com cabeçalhos Resultado e Líquido
            # Esta é a tabela do RESUMO no topo, não a tabela de apostas individuais
            try:
                self.log_status("  🔍 Procurando tabela de RESUMO...")
                
                # Procurar todas as tabelas
                tabelas = driver.find_elements(By.TAG_NAME, "table")
                
                for idx_tabela, tabela in enumerate(tabelas):
                    # Procurar cabeçalhos desta tabela
                    cabecalhos = tabela.find_elements(By.TAG_NAME, "th")
                    
                    if len(cabecalhos) == 0:
                        continue
                    
                    # Verificar se tem as colunas Resultado e Líquido
                    colunas = {}
                    for i, th in enumerate(cabecalhos):
                        texto = th.text.strip().lower()
                        if "resultado" in texto:
                            colunas['resultado'] = i
                        if "líquido" in texto or "liquido" in texto:
                            colunas['liquido'] = i
                    
                    # Se encontrou ambas as colunas
                    if 'resultado' in colunas and 'liquido' in colunas:
                        self.log_status(f"  ✅ Tabela de RESUMO encontrada (tabela #{idx_tabela + 1})")
                        self.log_status(f"  📊 Resultado na coluna {colunas['resultado'] + 1}, Líquido na coluna {colunas['liquido'] + 1}")
                        
                        # Procurar a PRIMEIRA linha de dados (não cabeçalho)
                        linhas = tabela.find_elements(By.TAG_NAME, "tr")
                        
                        for linha in linhas:
                            celulas = linha.find_elements(By.TAG_NAME, "td")
                            
                            if len(celulas) == 0:
                                continue
                            
                            # Extrair RESULTADO
                            if len(celulas) > colunas['resultado']:
                                texto = celulas[colunas['resultado']].text.strip()
                                if re.match(r'-?\d+[\.,]\d+', texto):
                                    resultado = self.converter_valor(texto)
                                    self.log_status(f"  💵 RESULTADO: {texto} → {resultado}")
                            
                            # Extrair LÍQUIDO
                            if len(celulas) > colunas['liquido']:
                                texto = celulas[colunas['liquido']].text.strip()
                                if re.match(r'-?\d+[\.,]\d+', texto):
                                    liquido = self.converter_valor(texto)
                                    self.log_status(f"  💰 LÍQUIDO: {texto} → {liquido}")
                            
                            # Se encontrou ambos, parar
                            if resultado is not None and liquido is not None:
                                metodo_usado = "Tabela de Resumo (topo)"
                                break
                        
                        # Se encontrou os valores, não precisa procurar outras tabelas
                        if resultado is not None and liquido is not None:
                            break
                
            except Exception as e:
                self.log_status(f"  ⚠️ Método 1 falhou: {str(e)}")
            
            # MÉTODO 2: Regex no HTML procurando APENAS no início (resumo)
            if resultado is None or liquido is None:
                self.log_status("  🔄 Tentando método regex...")
                try:
                    # Pegar apenas os primeiros 5000 caracteres (onde está o resumo)
                    html_resumo = html[:5000]
                    
                    if resultado is None:
                        match = re.search(r'Resultado[^>]*>[\s\S]{0,200}?(-?\d+[\.,]\d+[\.,]?\d*)', html_resumo, re.IGNORECASE)
                        if match:
                            resultado = self.converter_valor(match.group(1))
                            self.log_status(f"  💵 RESULTADO (regex): {match.group(1)} → {resultado}")
                    
                    if liquido is None:
                        match = re.search(r'Líquido[^>]*>[\s\S]{0,200}?(-?\d+[\.,]\d+[\.,]?\d*)', html_resumo, re.IGNORECASE)
                        if match:
                            liquido = self.converter_valor(match.group(1))
                            self.log_status(f"  💰 LÍQUIDO (regex): {match.group(1)} → {liquido}")
                    
                    if resultado is not None and liquido is not None:
                        metodo_usado = "Regex (resumo)"
                
                except Exception as e:
                    self.log_status(f"  ⚠️ Método 2 falhou: {str(e)}")
            
            if metodo_usado:
                self.log_status(f"  ✅ Método: {metodo_usado}")
            else:
                self.log_status(f"  ❌ Nenhum valor encontrado")
            
            return {
                'data': data,
                'resultado': resultado,
                'liquido': liquido,
                'metodo': metodo_usado
            }
            
        except Exception as e:
            self.log_status(f"⚠️ Erro ao extrair: {str(e)}")
            return {
                'data': None,
                'resultado': None,
                'liquido': None,
                'metodo': None
            }
    
    def clicar_seta_esquerda(self, driver):
        """Clica na seta ESQUERDA (←) para voltar semana"""
        try:
            script = """
            var botoes = document.querySelectorAll('button');
            for(var i = 0; i < botoes.length; i++) {
                var svg = botoes[i].querySelector('svg');
                if(svg) {
                    var use = svg.querySelector('use');
                    if(use && use.getAttribute('xlink:href').includes('chevron-left')) {
                        botoes[i].click();
                        return true;
                    }
                }
            }
            if(botoes.length > 0) {
                botoes[0].click();
                return true;
            }
            return false;
            """
            return driver.execute_script(script)
        except:
            return False
    
    def converter_valor(self, valor_str):
        """Converte string de valor para float (número)"""
        try:
            valor_limpo = str(valor_str).replace('.', '').replace(',', '.')
            valor_limpo = re.sub(r'[^\d\.\-]', '', valor_limpo)
            return float(valor_limpo)
        except:
            return 0.0
    
    def formatar_valor(self, valor):
        """Formata valor para padrão brasileiro (apenas para exibição)"""
        if valor >= 0:
            return f"+{valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        else:
            return f"{valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    
    def processar_dados(self, url, data_limite):
        self.extract_btn.config(state=tk.DISABLED)
        self.progress.start()
        
        self.log_status("🔄 Iniciando extração...")
        self.log_status(f"🔗 URL: {url}")
        self.log_status(f"📅 Data limite: {data_limite}")
        
        driver = None
        lista_semanas = []
        
        try:
            self.log_status("🌐 Iniciando navegador Chrome...")
            chrome_options = Options()
            
            if not self.mostrar_navegador.get():
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--start-maximized")
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.set_page_load_timeout(20)
            
            self.log_status("✅ Navegador iniciado!")
            
            self.log_status("📡 Acessando página...")
            driver.get(url)
            time.sleep(4)
            
            data_limite_obj = datetime.strptime(data_limite, "%d/%m/%Y")
            
            # Extrair nome do cliente
            nome_cliente = "Cliente"
            try:
                titulo = driver.find_element(By.XPATH, "//h1 | //h2")
                nome_cliente = titulo.text.strip()
                self.log_status(f"👤 Cliente: {nome_cliente}")
            except:
                pass
            
            self.log_status("")
            self.log_status("=" * 60)
            self.log_status("📋 EXTRAINDO SEMANAS (Resumo do Topo)...")
            self.log_status("=" * 60)
            self.log_status("")
            
            semana_num = 1
            tentativas_falhas = 0
            data_anterior = None
            
            while semana_num <= 100:
                self.log_status(f"📅 Semana {semana_num}:")
                
                # Extrair dados
                dados = self.extrair_dados_completos(driver)
                
                if dados['resultado'] is not None or dados['liquido'] is not None:
                    resultado = dados['resultado'] if dados['resultado'] is not None else 0.0
                    liquido = dados['liquido'] if dados['liquido'] is not None else 0.0
                    
                    status = "✅ GANHOU" if liquido > 0 else "❌ PERDEU"
                    
                    lista_semanas.append({
                        'Semana': semana_num,
                        'Período': dados['data'] or 'N/A',
                        'Resultado': resultado,
                        'Líquido': liquido,
                        'Método': dados['metodo'],
                        'Status': status
                    })
                    
                    tentativas_falhas = 0
                else:
                    self.log_status(f"  ⚠️ Sem dados")
                    tentativas_falhas += 1
                
                self.log_status("")
                
                # Verificar data limite
                if dados['data']:
                    try:
                        match = re.search(r'(\d{2}/\d{2}/\d{4})', dados['data'])
                        if match:
                            data_pagina = datetime.strptime(match.group(1), "%d/%m/%Y")
                            
                            if data_pagina < data_limite_obj:
                                self.log_status(f"🏁 Data limite atingida!")
                                break
                            
                            if data_anterior and data_anterior == dados['data']:
                                self.log_status(f"🏁 Fim do histórico")
                                break
                            
                            data_anterior = dados['data']
                    except:
                        pass
                
                if tentativas_falhas >= 3:
                    self.log_status("🏁 Muitas falhas")
                    break
                
                # Voltar semana
                if self.clicar_seta_esquerda(driver):
                    time.sleep(2.5)
                    semana_num += 1
                else:
                    self.log_status("🏁 Não conseguiu voltar mais")
                    break
            
            # Processar dados
            self.log_status("")
            self.log_status("=" * 60)
            self.log_status("📊 CALCULANDO TOTAIS...")
            self.log_status("=" * 60)
            
            semanas_ganhas = []
            semanas_perdidas = []
            total_resultado = 0.0
            
            for semana in lista_semanas:
                liquido = semana['Líquido']
                resultado = semana['Resultado']
                
                total_resultado += resultado
                
                if liquido > 0:
                    semanas_ganhas.append(liquido)
                elif liquido < 0:
                    semanas_perdidas.append(liquido)
            
            qtd_ganhas = len(semanas_ganhas)
            qtd_perdidas = len(semanas_perdidas)
            total_ganhas = sum(semanas_ganhas)
            total_perdidas = sum(semanas_perdidas)
            total_liquido = total_ganhas + total_perdidas
            
            self.log_status("")
            self.log_status(f"📊 Histórico cliente {nome_cliente}")
            self.log_status("")
            self.log_status(f"❌ Semanas perdidas: {qtd_perdidas} / {self.formatar_valor(total_perdidas)}")
            self.log_status(f"✅ Semanas ganhas: {qtd_ganhas} / {self.formatar_valor(total_ganhas)}")
            self.log_status("")
            self.log_status(f"📈 Geral (Soma Resultado): {self.formatar_valor(total_resultado)}")
            self.log_status(f"💰 Líquido Total: {self.formatar_valor(total_liquido)}")
            self.log_status("=" * 60)
            
            # Criar Excel
            self.log_status("")
            self.log_status("📝 Gerando Excel...")
            
            # ABA 1: LISTA DE SEMANAS
            if lista_semanas:
                df_semanas = pd.DataFrame(lista_semanas)
            else:
                df_semanas = pd.DataFrame({'Mensagem': ['Nenhum dado encontrado']})
            
            # ABA 2: RESUMO
            resumo = {
                'Descrição': [
                    f'Histórico cliente {nome_cliente}',
                    '',
                    'Semanas perdidas',
                    'Semanas ganhas',
                    '',
                    'Geral (Soma Resultado)',
                    'Líquido Total'
                ],
                'Quantidade': [
                    '',
                    '',
                    qtd_perdidas,
                    qtd_ganhas,
                    '',
                    qtd_ganhas + qtd_perdidas,
                    ''
                ],
                'Valor': [
                    '',
                    '',
                    total_perdidas,
                    total_ganhas,
                    '',
                    total_resultado,
                    total_liquido
                ]
            }
            df_resumo = pd.DataFrame(resumo)
            
            # Salvar Excel
            caminho_arquivo = self.save_path.get()
            with pd.ExcelWriter(caminho_arquivo, engine='openpyxl') as writer:
                df_semanas.to_excel(writer, sheet_name='Lista de Semanas', index=False)
                df_resumo.to_excel(writer, sheet_name='Resumo', index=False)
                
                # Formatar números no Excel
                workbook = writer.book
                worksheet_semanas = writer.sheets['Lista de Semanas']
                worksheet_resumo = writer.sheets['Resumo']
                
                # Formato de número
                from openpyxl.styles import numbers
                
                # Formatar colunas Resultado (C) e Líquido (D)
                for row in range(2, len(lista_semanas) + 2):
                    worksheet_semanas[f'C{row}'].number_format = '#,##0.00'
                    worksheet_semanas[f'D{row}'].number_format = '#,##0.00'
                
                # Formatar coluna Valor no Resumo
                for row in range(2, 9):
                    worksheet_resumo[f'C{row}'].number_format = '#,##0.00'
            
            self.log_status(f"✅ Relatório salvo: {caminho_arquivo}")
            self.log_status("🎉 Extração concluída!")
            self.log_status("")
            self.log_status("🎯 Valores extraídos do RESUMO DO TOPO!")
            
            messagebox.showinfo(
                "Sucesso!",
                f"Relatório gerado!\n\n"
                f"Total de semanas: {len(lista_semanas)}\n\n"
                f"Histórico cliente {nome_cliente}\n\n"
                f"Semanas perdidas: {qtd_perdidas} / {self.formatar_valor(total_perdidas)}\n"
                f"Semanas ganhas: {qtd_ganhas} / {self.formatar_valor(total_ganhas)}\n\n"
                f"Geral (Soma Resultado): {self.formatar_valor(total_resultado)}\n"
                f"Líquido Total: {self.formatar_valor(total_liquido)}\n\n"
                f"✅ Valores do RESUMO DO TOPO!"
            )
            
        except Exception as e:
            self.log_status(f"❌ Erro: {str(e)}")
            import traceback
            self.log_status(f"❌ Detalhes: {traceback.format_exc()}")
            messagebox.showerror("Erro", f"Erro durante extração:\n{str(e)}")
        finally:
            if driver:
                self.log_status("🔒 Fechando navegador...")
                driver.quit()
            self.progress.stop()
            self.extract_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = RoboApostasApp(root)
    root.mainloop()