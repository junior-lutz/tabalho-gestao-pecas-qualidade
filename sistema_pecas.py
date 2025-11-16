
# Importação de bibliotecas necessárias
from dataclasses import dataclass  # Facilita a criação de classes simples
from typing import List, Optional, Dict  # Tipagem para listas e dicionários
import os  # Usado para comandos do sistema operacional
import platform  # Identifica o sistema operacional


# Função para limpar o console, tornando a interface mais amigável
def limpar_console():
    try:
        sistema = platform.system().lower()
        if sistema == 'windows':
            os.system('cls')
        else:
            os.system('clear')
    except:
        print('\n' * 50)


# Classe que representa uma peça, com atributos e método de exibição
@dataclass
class Peca:
    id: str
    peso: float
    cor: str
    comprimento: float

    def __str__(self):
        return f"Peça ID: {self.id} | Peso: {self.peso}g | Cor: {self.cor} | Comprimento: {self.comprimento}cm"


# Classe responsável por validar se a peça atende aos critérios de qualidade
class Validador:
    PESO_MIN = 95.0
    PESO_MAX = 105.0
    CORES_ACEITAS = ["azul", "verde"]
    COMPRIMENTO_MIN = 10.0
    COMPRIMENTO_MAX = 20.0
    
    @classmethod
    def validar_peca(cls, peca: Peca) -> tuple[bool, List[str]]:
        motivos_reprovacao = []
        # Verifica peso
        if peca.peso < cls.PESO_MIN or peca.peso > cls.PESO_MAX:
            motivos_reprovacao.append(f"Peso fora do padrão ({cls.PESO_MIN}-{cls.PESO_MAX}g): {peca.peso}g")
        # Verifica cor
        if peca.cor.lower() not in cls.CORES_ACEITAS:
            motivos_reprovacao.append(f"Cor não aceita (aceitas: {', '.join(cls.CORES_ACEITAS)}): {peca.cor}")
        # Verifica comprimento
        if peca.comprimento < cls.COMPRIMENTO_MIN or peca.comprimento > cls.COMPRIMENTO_MAX:
            motivos_reprovacao.append(f"Comprimento fora do padrão ({cls.COMPRIMENTO_MIN}-{cls.COMPRIMENTO_MAX}cm): {peca.comprimento}cm")
        aprovada = len(motivos_reprovacao) == 0
        return aprovada, motivos_reprovacao


# Classe que representa uma caixa para armazenar peças aprovadas
class Caixa:
    CAPACIDADE_MAXIMA = 10  # Cada caixa pode armazenar até 10 peças
    
    def __init__(self, id_caixa: int):
        self.id = id_caixa
        self.pecas: List[Peca] = []
        self.fechada = False
    
    def adicionar_peca(self, peca: Peca) -> bool:
        # Adiciona peça se houver espaço e caixa não estiver fechada
        if self.esta_cheia() or self.fechada:
            return False
        self.pecas.append(peca)
        if len(self.pecas) >= self.CAPACIDADE_MAXIMA:
            self.fechar()
        return True
    
    def esta_cheia(self) -> bool:
        return len(self.pecas) >= self.CAPACIDADE_MAXIMA
    
    def fechar(self):
        self.fechada = True
    
    def __str__(self):
        status = "Fechada" if self.fechada else "Aberta"
        return f"Caixa {self.id}: {len(self.pecas)}/{self.CAPACIDADE_MAXIMA} peças - {status}"


# Classe principal que gerencia todo o sistema de produção e controle de qualidade
class SistemaProducao:
    def __init__(self):
        self.caixas: List[Caixa] = []  # Lista de caixas utilizadas
        self.pecas_aprovadas: List[Peca] = []  # Peças que passaram na validação
        self.pecas_reprovadas: Dict[str, Dict] = {}  # Peças reprovadas e motivos
        self.historico_processamento: List[Dict] = []  # Histórico de todas as peças processadas
        self.estatisticas: Dict = {
            'total_processadas': 0,
            'total_aprovadas': 0,
            'total_reprovadas': 0,
            'motivos_reprovacao': {},
            'taxa_aprovacao': 0.0
        }
        self.caixa_atual: Optional[Caixa] = None  # Caixa em uso
        self.contador_caixas = 0  # Contador para criar novas caixas
    
    # Processa uma peça: valida, armazena e atualiza estatísticas
    def processar_peca(self, peca: Peca):
        print(f"\n🔍 Processando: {peca}")
        self.estatisticas['total_processadas'] += 1
        aprovada, motivos = Validador.validar_peca(peca)
        registro_historico = {
            'id_peca': peca.id,
            'peso': peca.peso,
            'cor': peca.cor,
            'comprimento': peca.comprimento,
            'aprovada': aprovada,
            'motivos_reprovacao': motivos if not aprovada else [],
            'timestamp': f"2025-11-11 {12 + len(self.historico_processamento)}:00:00",
            'caixa_id': None
        }
        if aprovada:
            print(f"✅ Peça APROVADA")
            self.pecas_aprovadas.append(peca)
            self.estatisticas['total_aprovadas'] += 1
            caixa_id = self._armazenar_peca(peca)
            registro_historico['caixa_id'] = caixa_id
        else:
            print(f"❌ Peça REPROVADA")
            for motivo in motivos:
                print(f"   - {motivo}")
            self.pecas_reprovadas[peca.id] = {
                'peca': {
                    'id': peca.id,
                    'peso': peca.peso,
                    'cor': peca.cor,
                    'comprimento': peca.comprimento
                },
                'motivos': motivos,
                'timestamp': registro_historico['timestamp']
            }
            self.estatisticas['total_reprovadas'] += 1
            for motivo in motivos:
                if motivo in self.estatisticas['motivos_reprovacao']:
                    self.estatisticas['motivos_reprovacao'][motivo] += 1
                else:
                    self.estatisticas['motivos_reprovacao'][motivo] = 1
        self.historico_processamento.append(registro_historico)
        if self.estatisticas['total_processadas'] > 0:
            self.estatisticas['taxa_aprovacao'] = (
                self.estatisticas['total_aprovadas'] / self.estatisticas['total_processadas']
            ) * 100
    
    def _armazenar_peca(self, peca: Peca) -> int:
        if self.caixa_atual is None or self.caixa_atual.esta_cheia():
            self._criar_nova_caixa()
        
        sucesso = self.caixa_atual.adicionar_peca(peca)
        if not sucesso:
            self._criar_nova_caixa()
            self.caixa_atual.adicionar_peca(peca)
        
        print(f"📦 Armazenada na {self.caixa_atual}")
        
        if self.caixa_atual.fechada:
            print(f"🔒 Caixa {self.caixa_atual.id} fechada (capacidade máxima atingida)")
        
        return self.caixa_atual.id
    
    def _criar_nova_caixa(self):
        self.contador_caixas += 1
        nova_caixa = Caixa(self.contador_caixas)
        self.caixas.append(nova_caixa)
        self.caixa_atual = nova_caixa
        print(f"📦 Nova caixa criada: Caixa {nova_caixa.id}")
    
    def gerar_relatorio(self):
        print("\n" + "="*50)
        print("📊 RELATÓRIO CONSOLIDADO DE PRODUÇÃO")
        print("="*50)
        
        print(f"\n🔢 RESUMO GERAL:")
        print(f"   Total de peças processadas: {self.estatisticas['total_processadas']}")
        print(f"   ✅ Peças aprovadas: {self.estatisticas['total_aprovadas']}")
        print(f"   ❌ Peças reprovadas: {self.estatisticas['total_reprovadas']}")
        print(f"   📈 Taxa de aprovação: {self.estatisticas['taxa_aprovacao']:.1f}%")
        
        if self.pecas_reprovadas:
            print(f"\n❌ DETALHES DAS REPROVAÇÕES:")
            for id_peca, dados in self.pecas_reprovadas.items():
                peca_info = dados['peca']
                motivos = dados['motivos']
                timestamp = dados['timestamp']
                print(f"   • {id_peca} ({timestamp}): {', '.join(motivos)}")
                print(f"     └─ Peso: {peca_info['peso']}g | Cor: {peca_info['cor']} | Comprimento: {peca_info['comprimento']}cm")
            
            print(f"\n📊 MOTIVOS DE REPROVAÇÃO (frequência):")
            motivos_ordenados = sorted(
                self.estatisticas['motivos_reprovacao'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )
            for motivo, count in motivos_ordenados:
                print(f"   • {motivo}: {count} ocorrência(s)")
        
        print(f"\n📦 CAIXAS UTILIZADAS:")
        print(f"   Quantidade total de caixas: {len(self.caixas)}")
        
        if self.caixas:
            caixas_fechadas = sum(1 for caixa in self.caixas if caixa.fechada)
            caixas_abertas = len(self.caixas) - caixas_fechadas
            
            print(f"   🔒 Caixas fechadas: {caixas_fechadas}")
            print(f"   📦 Caixas abertas: {caixas_abertas}")
            
            print(f"\n   Detalhes das caixas:")
            for caixa in self.caixas:
                print(f"   • {caixa}")
                ids_pecas = [peca.id for peca in caixa.pecas]
                if ids_pecas:
                    print(f"     └─ Peças: {', '.join(ids_pecas)}")
        
        print("\n" + "="*50)
    
    def obter_historico_completo(self) -> List[Dict]:
        return self.historico_processamento.copy()
    
    def obter_estatisticas(self) -> Dict:
        return self.estatisticas.copy()
    
    def obter_pecas_por_caixa(self) -> Dict[int, List[str]]:
        pecas_por_caixa = {}
        for caixa in self.caixas:
            pecas_por_caixa[caixa.id] = [peca.id for peca in caixa.pecas]
        return pecas_por_caixa
    
    def salvar_dados_json(self) -> Dict:
        dados_completos = {
            'estatisticas': self.estatisticas,
            'historico_processamento': self.historico_processamento,
            'pecas_reprovadas': self.pecas_reprovadas,
            'caixas': {
                caixa.id: {
                    'id': caixa.id,
                    'fechada': caixa.fechada,
                    'quantidade_pecas': len(caixa.pecas),
                    'pecas': [
                        {
                            'id': peca.id,
                            'peso': peca.peso,
                            'cor': peca.cor,
                            'comprimento': peca.comprimento
                        } for peca in caixa.pecas
                    ]
                } for caixa in self.caixas
            },
            'pecas_aprovadas': [
                {
                    'id': peca.id,
                    'peso': peca.peso,
                    'cor': peca.cor,
                    'comprimento': peca.comprimento
                } for peca in self.pecas_aprovadas
            ]
        }
        return dados_completos


# Função para validar entrada de números decimais (float)
def validar_entrada_float(prompt: str, valor_min: float = None, valor_max: float = None) -> float:
    while True:
        try:
            valor = float(input(prompt))
            if valor_min is not None and valor < valor_min:
                print(f"❌ Valor deve ser maior ou igual a {valor_min}")
                continue
            if valor_max is not None and valor > valor_max:
                print(f"❌ Valor deve ser menor ou igual a {valor_max}")
                continue
            return valor
        except ValueError:
            print("❌ Por favor, digite um número válido!")


# Função para validar entrada de texto (string)
def validar_entrada_string(prompt: str, opcoes_validas: list = None) -> str:
    while True:
        valor = input(prompt).strip()
        if not valor:
            print("❌ Por favor, digite um valor!")
            continue
        if opcoes_validas and valor.lower() not in [op.lower() for op in opcoes_validas]:
            print(f"❌ Opções válidas: {', '.join(opcoes_validas)}")
            continue
        return valor


# Função para cadastrar uma nova peça, coletando dados do usuário
def cadastrar_peca(sistema: SistemaProducao) -> bool:
    limpar_console()
    print("\n" + "="*40)
    print("➕ CADASTRO DE NOVA PEÇA")
    print("="*40)
    try:
        id_peca = validar_entrada_string("🆔 Digite o ID da peça: ")
        # Verifica se o ID já foi processado
        if any(reg['id_peca'] == id_peca for reg in sistema.historico_processamento):
            print(f"⚠️  Peça com ID '{id_peca}' já foi processada!")
            continuar = input("Deseja continuar mesmo assim? (S/n): ").lower()
            if continuar not in ['', 's', 'sim', 'y', 'yes']:
                return False
        print(f"\n⚖️  Critério de qualidade: Peso entre {Validador.PESO_MIN}g e {Validador.PESO_MAX}g")
        peso = validar_entrada_float("⚖️  Digite o peso (em gramas): ", 0)
        cores_aceitas = Validador.CORES_ACEITAS
        print(f"\n🎨 Critério de qualidade: Cores aceitas: {', '.join(cores_aceitas)}")
        cor = validar_entrada_string("🎨 Digite a cor da peça: ")
        print(f"\n📏 Critério de qualidade: Comprimento entre {Validador.COMPRIMENTO_MIN}cm e {Validador.COMPRIMENTO_MAX}cm")
        comprimento = validar_entrada_float("📏 Digite o comprimento (em cm): ", 0)
        peca = Peca(id_peca, peso, cor, comprimento)
        print(f"\n📋 RESUMO DA PEÇA:")
        print(f"   {peca}")
        confirmar = input("\n✅ Confirmar cadastro? (S/n): ").lower()
        if confirmar in ['', 's', 'sim', 'y', 'yes']:
            sistema.processar_peca(peca)
            return True
        else:
            print("❌ Cadastro cancelado!")
            return False
    except KeyboardInterrupt:
        print("\n❌ Cadastro cancelado pelo usuário!")
        return False

def exibir_menu_principal():
    limpar_console()
    print("\n" + "="*50)
    print("🏭 SISTEMA DE CONTROLE DE PRODUÇÃO E QUALIDADE")
    print("="*50)
    print("1️⃣  Cadastrar nova peça")
    print("2️⃣  Ver relatório consolidado")
    print("3️⃣  Ver estatísticas em tempo real")
    print("4️⃣  Ver histórico de processamento")
    print("5️⃣  Ver peças por caixa")
    print("6️⃣  Ver critérios de qualidade")
    print("0️⃣  Sair")
    print("="*50)

def exibir_criterios_qualidade():
    print("\n" + "="*40)
    print("📋 CRITÉRIOS DE QUALIDADE")
    print("="*40)
    print(f"⚖️  Peso: entre {Validador.PESO_MIN}g e {Validador.PESO_MAX}g")
    print(f"🎨 Cor: {', '.join(Validador.CORES_ACEITAS)}")
    print(f"📏 Comprimento: entre {Validador.COMPRIMENTO_MIN}cm e {Validador.COMPRIMENTO_MAX}cm")
    print("="*40)

def aguardar_comando_volta():
    print("\n" + "-"*30)
    input("📄 Pressione ENTER para voltar ao menu principal...")

def menu_cadastro(sistema: SistemaProducao):
    while True:
        resultado = cadastrar_peca(sistema)
        print("\n" + "-"*40)
        print("🔄 OPÇÕES DE CADASTRO:")
        print("1️⃣  Cadastrar outra peça")
        print("0️⃣  Voltar ao menu principal")
        print("-"*40)
        
        escolha = input("👉 Escolha: ").strip()
        if escolha == "0":
            break
        elif escolha != "1":
            print("❌ Opção inválida! Continuando...")

def menu_relatorio(sistema: SistemaProducao):
    while True:
        limpar_console()
        sistema.gerar_relatorio()
        print("\n" + "-"*40)
        print("🔄 OPÇÕES DE RELATÓRIO:")
        print("1️⃣  Atualizar relatório")
        print("0️⃣  Voltar ao menu principal")
        print("-"*40)
        
        escolha = input("👉 Escolha: ").strip()
        if escolha == "0":
            break
        elif escolha != "1":
            print("❌ Opção inválida! Atualizando relatório...")

def menu_estatisticas(sistema: SistemaProducao):
    while True:
        limpar_console()
        print("\n📊 ESTATÍSTICAS EM TEMPO REAL:")
        stats = sistema.obter_estatisticas()
        for chave, valor in stats.items():
            print(f"   📈 {chave}: {valor}")
        
        print("\n" + "-"*40)
        print("🔄 OPÇÕES DE ESTATÍSTICAS:")
        print("1️⃣  Atualizar estatísticas")
        print("0️⃣  Voltar ao menu principal")
        print("-"*40)
        
        escolha = input("👉 Escolha: ").strip()
        if escolha == "0":
            break
        elif escolha != "1":
            print("❌ Opção inválida! Atualizando estatísticas...")

def menu_historico(sistema: SistemaProducao):
    while True:
        limpar_console()
        historico = sistema.obter_historico_completo()
        print(f"\n📝 HISTÓRICO DE PROCESSAMENTO ({len(historico)} registros):")
        if historico:
            pagina = 0
            itens_por_pagina = 10
            
            while True:
                limpar_console()
                inicio = pagina * itens_por_pagina
                fim = min(inicio + itens_por_pagina, len(historico))
                
                print(f"\n� HISTÓRICO DE PROCESSAMENTO ({len(historico)} registros)")
                print(f"�📄 Página {pagina + 1} ({inicio + 1}-{fim} de {len(historico)}):")
                for i, registro in enumerate(historico[inicio:fim], inicio + 1):
                    status = "✅" if registro['aprovada'] else "❌"
                    caixa = f"Caixa {registro['caixa_id']}" if registro['caixa_id'] else "N/A"
                    print(f"   {i:2d}. {status} {registro['id_peca']} | {caixa} | {registro['timestamp']}")
                
                print("\n" + "-"*40)
                print("🔄 NAVEGAÇÃO DO HISTÓRICO:")
                opcoes = ["0️⃣  Voltar ao menu principal"]
                if pagina > 0:
                    opcoes.append("⬅️  Página anterior (a)")
                if fim < len(historico):
                    opcoes.append("➡️  Próxima página (p)")
                opcoes.append("🔄 Atualizar (r)")
                
                for opcao in opcoes:
                    print(opcao)
                print("-"*40)
                
                escolha = input("👉 Escolha: ").strip().lower()
                if escolha == "0":
                    return
                elif escolha == "a" and pagina > 0:
                    pagina -= 1
                elif escolha == "p" and fim < len(historico):
                    pagina += 1
                elif escolha == "r":
                    break
                else:
                    print("❌ Opção inválida!")
                    input("Pressione ENTER para continuar...")
        else:
            print("   Nenhuma peça processada ainda.")
            aguardar_comando_volta()
            return

def menu_caixas(sistema: SistemaProducao):
    while True:
        limpar_console()
        pecas_caixas = sistema.obter_pecas_por_caixa()
        print(f"\n📦 PEÇAS POR CAIXA ({len(pecas_caixas)} caixas):")
        if pecas_caixas:
            for caixa_id, lista_pecas in pecas_caixas.items():
                status = "🔒" if len(lista_pecas) >= 10 else "📦"
                print(f"   {status} Caixa {caixa_id}: {len(lista_pecas)}/10 peças")
                if lista_pecas:
                    for i in range(0, len(lista_pecas), 5):
                        grupo = ', '.join(lista_pecas[i:i+5])
                        print(f"      └─ {grupo}")
        else:
            print("   Nenhuma caixa criada ainda.")
        
        print("\n" + "-"*40)
        print("🔄 OPÇÕES DE CAIXAS:")
        print("1️⃣  Atualizar visualização")
        print("0️⃣  Voltar ao menu principal")
        print("-"*40)
        
        escolha = input("👉 Escolha: ").strip()
        if escolha == "0":
            break
        elif escolha != "1":
            print("❌ Opção inválida! Atualizando...")

def menu_criterios():
    limpar_console()
    exibir_criterios_qualidade()
    aguardar_comando_volta()


# Função principal que inicia o sistema e exibe o menu
def main():
    limpar_console()
    sistema = SistemaProducao()
    while True:
        try:
            exibir_menu_principal()
            opcao = input("👉 Escolha uma opção: ").strip()
            # Navegação do menu principal
            if opcao == "1":
                menu_cadastro(sistema)
            elif opcao == "2":
                menu_relatorio(sistema)
            elif opcao == "3":
                menu_estatisticas(sistema)
            elif opcao == "4":
                menu_historico(sistema)
            elif opcao == "5":
                menu_caixas(sistema)
            elif opcao == "6":
                menu_criterios()
            elif opcao == "0":
                print("\n👋 Obrigado por usar o Sistema de Produção!")
                print("📊 Estatísticas finais:")
                stats = sistema.obter_estatisticas()
                print(f"   Total processadas: {stats['total_processadas']}")
                print(f"   Taxa de aprovação: {stats['taxa_aprovacao']:.1f}%")
                break
            else:
                print("❌ Opção inválida! Tente novamente.")
        except KeyboardInterrupt:
            print("\n\n👋 Sistema encerrado pelo usuário!")
            break
        except Exception as e:
            print(f"❌ Erro inesperado: {e}")
            print("Tente novamente ou reinicie o sistema.")

# Ponto de entrada do programa
if __name__ == "__main__":
    main()