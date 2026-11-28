# Segundo caso: G7 com OpenWrt na Vivo 2 (Curitiba), serviço no VEIP

Relato enviado por outro usuário, em 28/11/2026, com **outra unidade** do XZ000-G7 BR V1.0 (4 MB) e **outra região da Vivo**. Este caso seguiu o método de [OpenWrt sem adaptador serial](openwrt-sem-adaptador-serial.md) e as [ferramentas](../ferramentas/README.md) deste repositório. **Resultado: internet funcionando pelo G7, primeiro com o PC discando o PPPoE e depois com um roteador.**

Serial GPON, senha/SLID, MACs, IPs e identificadores da conexão foram omitidos, seguindo o critério de [fontes](fontes.md).

## Diferenças em relação ao caso original

| Item | Caso original | Este caso |
|---|---|---|
| Região | Vivo 1 (SP) | Vivo 2, ex-GVT (Curitiba/PR) |
| ONT substituída | MitraStar GPT-2741GNAC-N1 | MitraStar GPT-2741GNAC-N2 |
| OLT (ME 131 e `stats dump`) | Inferida como Huawei | `ALCL` (Nokia/Alcatel); OLT-G versão `06 02 04 00 00 02` |
| VLAN de internet | 10 (mais 30 de gerência) | 600 (nenhuma outra apareceu) |
| Firmware TP-Link antes da troca | O5 sem internet | Igual: O5, cerca de 550 mensagens OMCI em cada sentido, PPPoE com erro 651 |

## Diagnóstico com o firmware TP-Link (TripleOxygen 1.0, build 230927)

Coleta feita só com leitura, com a fibra conectada, logo depois de instalar o firmware TripleOxygen e antes de gravar o OpenWrt. Foi usado `gc_omcicli mib get`, com `gccli consoleRedir on`. Os comandos estão em [`coleta-fase2.py`](../ferramentas/coleta-fase2.py).

| ME | O que a OLT deixou |
|---|---|
| 256 ONU-G | `trafficmanagentdoptio: 02`. O firmware de fábrica já anuncia 2, como o [teste com a fibra](teste-fibra-2026-11-14.md) observou |
| 262 T-CONT | Entidade 0x8000 com **Alloc-ID 311**; as demais livres (0x00FF) |
| 268 GEM port network CTP | **GEM 311** no T-CONT 0x8000, direção 3 (bidirecional). As GEMs 0x07FE e 0x07FF só descem (multicast/broadcast) |
| 266 GEM interworking TP | 0x0137 (GEM 311) → service profile 0x4102 |
| 130 Mapeador 802.1p | 0x4102: as prioridades 0 a 7 vão todas para a GEM 311 |
| 84 VLAN tagging filter | Bridge ports 0x4102 e 0x410B: **VID 600** (`02 58`) |
| 171 Extended VLAN tagging | Entidade 0x0401, **association type 0x0A (VEIP)**. Regras: sem tag → descarta; 1 tag e 2 tags "padrão" → descarta; **1 tag com VID 600 → mantém o VID 600** |

**Leitura:** com o firmware TP-Link, a OLT completou o provisionamento do serviço de internet (T-CONT, GEM, mapeador e VLAN). Mas pendurou esse serviço no **VEIP**, a interface virtual onde uma ONT HGU liga o roteador interno, e não na porta Ethernet física. O sintoma era o mesmo de sempre: O5, OMCI sem erros e quase nenhum tráfego de subida. Com isso, a hipótese mais provável para a falha **neste caso** é que o firmware TP-Link não liga o serviço do VEIP à porta LAN. Não é falta de GEM.

Isso conversa com a dúvida deixada no [teste com a fibra](teste-fibra-2026-11-14.md): se o firmware de fábrica já anuncia `Traffic management option = 2`, a falha com ele "tinha outra causa". Aqui a causa provável aparece nos dados, mas continua sendo **hipótese**: não houve teste isolando o VEIP no firmware TP-Link.

## Instalação

Igual ao [procedimento original](openwrt-sem-adaptador-serial.md), sem adaptador serial:
- firmware TripleOxygen 1.0 instalado pela página web, com a fibra desconectada, e assinatura minisign conferida;
- Telnet `root`/`root`;
- `/proc/mtd` igual ao documentado: `whole` 4 MiB, `uboot`, `kernel` 0x170000, `rootfs` 0x240000, `misc`, `hwconfig`, setores de 4 KiB.

| Etapa | Observado |
|---|---|
| Envio do `g7dump`/`g7flash` para `/var/tmp` | Os dois conferidos byte a byte: o próprio `g7dump` devolveu cada arquivo enviado, para comparação |
| Backup | `mtd0` lido duas vezes, cópias idênticas; `mtd1` a `mtd5` iguais aos trechos do `mtd0`; `firmware.bin` com 3.866.624 bytes |
| Ensaio (`g7flash` sem `--write`) | Imagem, CRC e cabeçalho `03000003` OK; `mtd2`/`mtd3` graváveis (flags 0xc00); `WDCR=0x00000007`; `ENSAIO OK` |
| Gravação (`--write`) | O log do `g7flash` estava no bloco 56 de 59 quando o Telnet caiu, no reinício. O OpenWrt respondeu por SSH em menos de 1 minuto |
| Primeiro boot | `OpenWrt SNAPSHOT r0+37800-2d70e38661`, Linux 6.18.55; partições `u-boot`, `firmware`, `kernel`, `rootfs`, `rootfs_data`, `misc` e `hwconfig` |

`g7dump.c` e `g7flash.c` foram usados **sem alteração**. Foram acrescentados scripts que fazem as conferências sozinhos e terminam em `OK` ou `PARE` (veja o [README das ferramentas](../ferramentas/README.md#conferência-automática)).

## Compilação e diferença de CRC

Ubuntu 24.04 no WSL, commit `2d70e38`, `tplink_xz000-g7.diffconfig`. Para chegar perto da build original, **todos** os feeds foram fixados, não só o LuCI:

```text
src-git packages https://git.openwrt.org/feed/packages.git^b986e7a60d3ca47158a831c2e2d60dcc9851da2e
src-git luci https://git.openwrt.org/project/luci.git^4a3d16e914564ccf239802ad8dd57026c3860dd0
src-git routing https://git.openwrt.org/feed/routing.git^ea8633da9c461a9bdc62a0323439d31180762e03
src-git telephony https://git.openwrt.org/feed/telephony.git^9bcb6d71db03377ff49ccb099be763add9a5b059
src-git video https://github.com/openwrt/video.git^97137d9e4bbf2d5b8fc74b49d2a8641f21855032
```

Os commits de `packages`, `routing`, `telephony` e `video` são os últimos até 13/11/2026.

| | Build original | Esta build |
|---|---|---|
| Tamanho | 3.408.146 | 3.408.148 |
| CRC32 | `24e017d1` | `6b70af15` |

Os 2 bytes de diferença estão só nos metadados do fim da imagem (`FWx0`), depois do squashfs, que é preenchido até 0x340000. A revisão gravada saiu `r0+37800-2d70e38661`, e não `r37800-2d70e38661`. Isso depende de como o repositório foi clonado. Como a revisão também vai dentro do rootfs, o CRC muda de qualquer forma.

## Configuração do OpenWrt

| Campo (`uci`, `omci`) | Valor |
|---|---|
| `main.serial`, `main.password` | Os da MitraStar (omitidos) |
| `main.vendor_id` / `main.equipment_id` | `MSTC` / `GPT-2741GNAC-N2` |
| `main.traffic_management_option` | `2` |
| `main.uni_count` | `1` |
| `main.olt_profile` | `nokia-alcl` |
| `vlan.mode` / `vlan.vid` | `tagged` / `600` |

Foi aplicado tudo de uma vez, seguido de um reinício, com base no [teste com a fibra](teste-fibra-2026-11-14.md). **Não houve ensaios isolando cada opção**, então não se sabe quais delas são de fato necessárias na Vivo 2.

## Resultado

| Verificação | Observado |
|---|---|
| OMCI após o boot | `OLT after activation: OLT requested MIB reset; 287 messages over 61 s (MIB reset 2, upload 1/206, create 19, set 19, delete 0, get 36), MIB sync 37` |
| Hardware | `SFU offload: LAN untagged <-> VLAN 600, GEM 311, T-CONT 1, bidirectional, queue 4`, cerca de 6 minutos depois do boot |
| PPPoE pelo PC (Windows, sem VLAN no adaptador) | Conectado com o usuário/senha padrão da Vivo; ping de 6 ms para 1.1.1.1 |
| PPPoE por um roteador Intelbras na LAN do G7 | `PAP authentication succeeded`; **IPv6 também funcionando** (prefixo delegado anunciado na LAN) |
| Download (Cloudflare, cabo, através do roteador) | cerca de 380 Mbit/s em 1 conexão; cerca de 480 Mbit/s ou mais em 4 conexões |

## Pendências

1. **Upload irregular:** três medições com `curl` contra o Cloudflare deram 73, 29 e 10 Mbit/s. Pode ser do método de medição. Falta confirmar com um teste de velocidade comum e comparar com o plano contratado.
2. Observação de estabilidade por algumas horas e reinício controlado do G7 com o roteador ligado.
3. Descobrir quais das opções da tabela acima são necessárias na Vivo 2 (ensaios um a um, como B1–B11).

## Observação sobre as releases do openwrt-galachip

Em 23/11/2026 o projeto publicou as releases R1.0 e R1.1. Elas são uma reescrita: drivers novos, U-Boot OpenWrt próprio e instalação oficial pela serial. O sysupgrade da R1.0 tem **3.408.146 bytes, o mesmo tamanho** da build original deste repositório, mas o CRC32 é `8e837456`, e não `24e017d1`. É outra imagem. Nenhuma das duas releases foi testada pelo método sem serial, que depende do U-Boot de fábrica. Este caso usou uma build local do `2d70e38`.

## Limites

- Uma unidade, uma OLT, um dia de teste.
- A leitura do ME 171 e a conclusão sobre o VEIP vêm da MIB do firmware TP-Link. Não houve captura OMCI dessa fase.
- Resultado positivo com OpenWrt não demonstra que o firmware TP-Link poderia funcionar com outro ajuste.
