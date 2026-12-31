# Renderizar carros no GitHub Actions

Você não precisa instalar nada. Cada carro é uma pasta dentro de `cars/`, e o GitHub renderiza sozinho.

## Como usar (pelo navegador)

1. No repositório, clique em **Add file > Create new file**.
2. No nome do arquivo, digite `cars/meu-carro/car.py` (as barras criam as pastas).
3. Cole o conteúdo do `car.py`. Para começar de um modelo pronto, abra `starters/dusk/car.py` (ou `wedge`, `tourer`, `rally`), clique em **Raw**, copie tudo e cole.
4. Opcional: crie `cars/meu-carro/render.env` com as opções (veja abaixo).
5. Clique em **Commit changes**.

Pronto: o workflow **Renderizar carro** começa na aba **Actions**.

## Ver o resultado

- Aba **Actions** > clique na execução > seção **Artifacts** no fim da página > baixe o zip com `pics/sheet.jpg`, as fotos de cada vista e o modelo (`.glb` etc., se você pediu).
- Se a execução falhar no passo **Medir o carro**, o carro não bateu com as medidas pedidas (`SIZE`). O log mostra o que está fora. Corrija o `car.py` e envie de novo.

## Renderizar de novo sem alterar nada

Actions > **Renderizar carro** > **Run workflow** > preencha `car` com `cars/meu-carro`.

## Opções (`cars/meu-carro/render.env`)

Um `CHAVE=valor` por linha. Tudo é opcional; os padrões estão abaixo.

```
LOOK=studio        # studio (fotos finais) | day (mostra amassados) | night (escuro, luzes acesas)
STYLE=paint        # paint | clay (só forma) | wire | lines | zebra (listras, para checar superfícies)
VIEWS=front,rear   # vistas: all (front,rear,nose,back,side,top) ou uma lista
RES=1600x900       # tamanho das fotos
N=24               # qualidade (amostras do Cycles): mais = mais limpo e mais lento
EXPORT=car.glb     # modelo: car.glb, car.fbx, car.obj, car.stl ou car.blend
```

Para as fotos finais: `LOOK=night`, `RES=2400x1350`, `N=96`, `VIEWS=hero,rear`.

## Limites

- Roda na CPU do runner (não há placa de vídeo). Uma vista em 1600x900 leva alguns minutos; `all` com `N=96` pode passar de uma hora. O limite do job está em 120 minutos.
- Cada carro é um job separado; vários carros no mesmo push rodam em paralelo.
- A versão do Blender está em `BLENDER_VERSION` no topo de `.github/workflows/render.yml`.
- As imagens e modelos ficam nos **Artifacts** por cerca de 90 dias, depois somem. Baixe o que quiser guardar.

## Como funciona

`.github/workflows/render.yml`:
1. Um push que altera algo em `cars/` descobre quais pastas `cars/<nome>/` mudaram e que têm `car.py`.
2. Para cada uma, instala o Blender (fica em cache), lê o `render.env`, mede o carro com `scripts/measure.py`, renderiza com `scripts/studio.sh` e envia os arquivos como Artifacts.

O resto da skill (`SKILL.md`, `CRAFT.md`, `starters/`, `scripts/`) continua igual, e você ainda pode usar tudo localmente com o Claude Code.
