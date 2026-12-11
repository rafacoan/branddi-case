"""Demonstração em um comando: gera de novo as saídas em saidas/.

Não toca em evidencias/ (execuções com LLM real e medição humana, que não se regeneram).

    python -m src.demo
"""
import shutil

from . import medicao, simulador, triagem
from .triagem import SAIDAS


def passo(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)


def main():
    # Apaga só o que esta demonstração gera de novo; o resto de saidas/ (ex.: pytest.txt, medição feita na
    # aplicação) e a pasta evidencias/ ficam intactos.
    for f in ("sugestoes.json", "sugestoes.csv", "fila_revisao.csv", "decisoes.jsonl", "integracao_sistema.json"):
        (SAIDAS / f).unlink(missing_ok=True)
    for d in ("volume", "teste_ia_indisponivel", "teste_kill_switch"):
        shutil.rmtree(SAIDAS / d, ignore_errors=True)
    passo("1. Capacidade: cenários do case")
    simulador.main(["--saida", str(SAIDAS / "capacidade.md")])
    simulador.main(["--equipe", "N1=7,N2=7", "--saida", str(SAIDAS / "capacidade_proposta_7x7.md")])
    simulador.main(["--equipe", "N1=10,N2=11", "--saida", str(SAIDAS / "capacidade_recomendado.md")])
    simulador.main(["--equipe", "N1=10,N2=11", "--pico", "0.15", "--saida", str(SAIDAS / "capacidade_estresse_pico.md")])
    passo("2. Triagem: amostra, falhas e volume")
    triagem.main(["sugerir", "--provedor", "indisponivel", "--saida", str(SAIDAS / "teste_ia_indisponivel")])
    triagem.main(["sugerir", "--sem-automacao", "--saida", str(SAIDAS / "teste_kill_switch")])
    triagem.main(["sugerir", "--entrada", str(triagem.RAIZ / "dados" / "casos_volume.csv"), "--saida", str(SAIDAS / "volume")])
    triagem.main(["sugerir"])
    passo("3. Revisão humana e exportação (2x, sem duplicar)")
    triagem.main(["revisar", "--decisoes", str(triagem.RAIZ / "dados" / "revisao_exemplo.csv")])
    triagem.main(["exportar"])
    triagem.main(["exportar"])
    passo("4. Antes x depois")
    import sys
    sys.argv = ["medicao"]
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        medicao.main()
    print(buf.getvalue())
    (SAIDAS / "medicao").mkdir(parents=True, exist_ok=True)
    (SAIDAS / "medicao" / "resumo.txt").write_text(buf.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
