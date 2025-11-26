
"""
Análise de Dados de Saúde - Regiões Brasileiras
Autor: Gabriel Maia
Data: Novembro 2025
"""

import pandas as pd
import numpy as np

# ============================================================
# CARREGAR DADOS
# ============================================================

def carregar_dados():
    """Carrega todos os arquivos CSV necessários"""

    dados = {
        'populacao': pd.read_csv('populacao_estado_2020_2024.csv'),
        'leitos_uti': pd.read_csv('leitos_uti_estado_2020_2024.csv'),
        'urgencia': pd.read_csv('urgencia_atendimento_estado_2020_2024.csv'),
        'obitos': pd.read_csv('obitos_cid10_estado_2020_2024.csv'),
        'permanencia': pd.read_csv('media_permanencia_leito_estado_2020_2024.csv'),
        'pib': pd.read_csv('pib_per_capita_estado_2013.csv')
    }

    print("✓ Dados carregados com sucesso!")
    return dados


# ============================================================
# CALCULAR INDICADORES
# ============================================================

def calcular_leitos_por_100k(leitos_df, populacao_df, ano='2024'):
    """Calcula leitos de UTI por 100 mil habitantes"""

    # Filtrar regiões (excluir Total)
    leitos = leitos_df[leitos_df['Unidade da Federação'] != 'Total'].copy()
    pop = populacao_df[populacao_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', ano]].copy()

    # Merge e cálculo
    resultado = leitos[['Unidade da Federação', ano]].merge(pop, on='Unidade da Federação')
    resultado.columns = ['Unidade da Federação', 'Leitos_UTI', 'População']
    resultado['Leitos_por_100k'] = (resultado['Leitos_UTI'] / resultado['População']) * 100000

    return resultado


def calcular_mortalidade(obitos_df, populacao_df, capitulo='Cap IX', ano='2024'):
    """Calcula mortalidade por 100 mil habitantes

    Capítulos CID-10 principais:
    - Cap I: Doenças infecciosas e parasitárias
    - Cap II: Neoplasias (tumores)
    - Cap IX: Doenças do aparelho circulatório
    - Cap X: Doenças do aparelho respiratório
    - Cap XX: Causas externas
    """

    obitos = obitos_df[obitos_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', capitulo]].copy()
    pop = populacao_df[populacao_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', ano]].copy()

    resultado = obitos.merge(pop, on='Unidade da Federação')
    resultado.columns = ['Unidade da Federação', 'Óbitos', 'População']
    resultado['Mortalidade_por_100k'] = (resultado['Óbitos'] / resultado['População']) * 100000

    return resultado


def calcular_urgencias_por_100k(urgencia_df, populacao_df, ano='2024'):
    """Calcula atendimentos de urgência por 100 mil habitantes"""

    urg = urgencia_df[urgencia_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', 'Urgência']].copy()
    pop = populacao_df[populacao_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', ano]].copy()

    resultado = urg.merge(pop, on='Unidade da Federação')
    resultado.columns = ['Unidade da Federação', 'Atendimentos_Urgência', 'População']
    resultado['Urgência_por_100k'] = (resultado['Atendimentos_Urgência'] / resultado['População']) * 100000

    return resultado


def calcular_razao_demanda_oferta(urgencia_df, leitos_df):
    """Calcula razão entre demanda (urgências) e oferta (leitos)"""

    urg = urgencia_df[urgencia_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', 'Urgência']].copy()
    leitos = leitos_df[leitos_df['Unidade da Federação'] != 'Total'][['Unidade da Federação', '2024']].copy()

    resultado = urg.merge(leitos, on='Unidade da Federação')
    resultado.columns = ['Unidade da Federação', 'Urgências', 'Leitos_UTI']
    resultado['Razão_Demanda_Oferta'] = resultado['Urgências'] / resultado['Leitos_UTI']

    return resultado


def calcular_media_movel(df, coluna, janela=3):
    """Calcula média móvel para suavizar tendências temporais"""

    df_copia = df.copy()
    df_copia[f'{coluna}_media_movel'] = df_copia[coluna].rolling(window=janela).mean()

    return df_copia


def gerar_relatorio_completo(dados):
    """Gera relatório com todos os indicadores"""

    print("\n" + "="*60)
    print("RELATÓRIO DE INDICADORES DE SAÚDE - 2024")
    print("="*60)

    # 1. Leitos por 100k
    leitos_100k = calcular_leitos_por_100k(dados['leitos_uti'], dados['populacao'])
    print("\n1. LEITOS DE UTI POR 100 MIL HABITANTES:")
    print(leitos_100k.to_string(index=False))

    # 2. Mortalidade cardiovascular
    mort_cardio = calcular_mortalidade(dados['obitos'], dados['populacao'], 'Cap IX')
    print("\n2. MORTALIDADE CARDIOVASCULAR POR 100 MIL HAB:")
    print(mort_cardio[['Unidade da Federação', 'Mortalidade_por_100k']].to_string(index=False))

    # 3. Urgências
    urgencias = calcular_urgencias_por_100k(dados['urgencia'], dados['populacao'])
    print("\n3. ATENDIMENTOS DE URGÊNCIA POR 100 MIL HAB:")
    print(urgencias[['Unidade da Federação', 'Urgência_por_100k']].to_string(index=False))

    # 4. Razão demanda/oferta
    razao = calcular_razao_demanda_oferta(dados['urgencia'], dados['leitos_uti'])
    print("\n4. RAZÃO DEMANDA/OFERTA (Urgências por leito):")
    print(razao[['Unidade da Federação', 'Razão_Demanda_Oferta']].to_string(index=False))

    # 5. Consolidar tudo
    relatorio = leitos_100k[['Unidade da Federação', 'Leitos_por_100k']].copy()
    relatorio = relatorio.merge(
        mort_cardio[['Unidade da Federação', 'Mortalidade_por_100k']], on='Unidade da Federação'
    ).merge(
        urgencias[['Unidade da Federação', 'Urgência_por_100k']], on='Unidade da Federação'
    ).merge(
        razao[['Unidade da Federação', 'Razão_Demanda_Oferta']], on='Unidade da Federação'
    )

    return relatorio


# ============================================================
# EXPORTAR RESULTADOS
# ============================================================

def exportar_para_csv(df, nome_arquivo):
    """Exporta DataFrame para CSV"""
    df.to_csv(nome_arquivo, index=False, encoding='utf-8-sig')
    print(f"✓ Arquivo salvo: {nome_arquivo}")


# ============================================================
# FUNÇÃO PRINCIPAL
# ============================================================

def main():
    """Função principal de execução"""

    # Carregar dados
    dados = carregar_dados()

    # Gerar relatório
    relatorio = gerar_relatorio_completo(dados)

    # Exportar resultado
    exportar_para_csv(relatorio, 'relatorio_indicadores_saude_estado.csv')

    print("\n" + "="*60)
    print("ANÁLISE CONCLUÍDA COM SUCESSO!")
    print("="*60)

    return relatorio

import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

def grafico_leitos_por_100k(relatorio):
    ax = sns.barplot(
        data=relatorio,
        y="Unidade da Federação",
        x="Leitos_por_100k",
        palette="deep",
        order=relatorio.sort_values("Leitos_por_100k", ascending=True)["Unidade da Federação"],
    )
    ax.set_title("Leitos de UTI por 100 mil habitantes (2024)")
    ax.set_xlabel("Leitos por 100 mil habitantes")
    ax.set_ylabel("Unidade da Federação")
    plt.tight_layout()
    plt.show()

def grafico_evolucao_leitos(leitos_uti):
    regioes = [r for r in leitos_uti['Unidade da Federação'] if r != "Total"]
    anos = ["2020", "2021", "2022", "2023", "2024"]
    for regiao in regioes:
        dados = leitos_uti[leitos_uti['Unidade da Federação'] == regiao]
        plt.plot(anos, [int(dados[ano]) for ano in anos], marker="o", label=regiao)
    plt.title("Evolução dos Leitos de UTI por Unidade da Federação (2020-2024)")
    plt.xlabel("Ano")
    plt.ylabel("Quantidade de leitos")
    plt.legend()
    plt.tight_layout()
    plt.show()

def grafico_comparativo_indicadores(relatorio):
    melted = relatorio.melt(
        id_vars="Unidade da Federação",
        value_vars=["Leitos_por_100k", "Mortalidade_por_100k", "Urgência_por_100k"],
        var_name="Indicador",
        value_name="Valor"
    )
    # Ajuste nas escalas para visualização (dividir urgências por 100)
    melted.loc[melted["Indicador"] == "Urgência_por_100k", "Valor"] /= 100
    ax = sns.barplot(
        data=melted,
        x="Unidade da Federação",
        y="Valor",
        hue="Indicador",
        palette="Set2"
    )
    ax.set_title("Indicadores de Saúde por Unidade da Federação (2024)\n(Urgências divididas por 100 para melhor visualização)")
    plt.tight_layout()
    plt.show()


# Executar se for o script principal
if __name__ == "__main__":
    resultado = main()
    grafico_leitos_por_100k(resultado)
    grafico_evolucao_leitos(pd.read_csv('leitos_uti_estado_2020_2024.csv'))
    grafico_comparativo_indicadores(resultado)

