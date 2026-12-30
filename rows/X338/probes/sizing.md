# Prospective size calculation

Pass tails, with worst-case union over the indicated copies. Pilot counts below are design assumptions. Predictive uses Jeffreys half counts. For upper gates use the complementary event. Bad pass is the chance of passing under the stated adverse rate, without pilot shrinkage.

|Gate (success)|Copies|Pilot n|Run n|Null|Minimum hits|Design p|Pass|Predictive pass|Bad p|Bad pass|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C caught or S/N/O kept|17|6000|16000|0.99|15872|0.999|1.00000000|1.00000000|0.98|6.442e-35|
|C reference and S/N/O shown|17|5700|15000|0.925|13958|0.942|1.00000000|0.99858255|0.91|4.394e-20|
|C miss|10|5700|15000|0.105|1673|0.14|1.00000000|0.99999999|0.08|8.844e-42|
|S/N/O no lost hit|7|5700|15000|0.985|14813|0.997|1.00000000|1.00000000|0.975|1.257e-27|
|E selected enough|2|12000|30000|quota|9000|0.43|1.00000000|1.00000000|0.25|8.911e-86|
|E withheld enough|2|12000|30000|quota|4500|0.35|1.00000000|1.00000000|0.1|6.779e-162|
|E shown|2|4800|9000|0.9|8174|0.93|1.00000000|0.99999581|0.88|7.358e-18|
|E reference|2|4800|9000|0.925|8390|0.945|0.99999988|0.99853502|0.91|1.019e-14|
|Mix all and added enough|2|30000|80000|quota|20000|0.31|1.00000000|1.00000000|0.2|4.343e-259|
|Mix withheld enough|1|30000|80000|quota|12000|0.6|1.00000000|1.00000000|0.1|0|
|Mix all and added coverage|2|9000|20000|0.9|18110|0.915|0.99999901|0.99554668|0.89|4.509e-13|

Whole pass at least 0.9999977 fixed and 0.9640583 predictive.

## Cost

|Cells|Pilot pairs|Run pairs|Pilot CPU h|Run CPU h|
|---|---:|---:|---:|---:|
|C and I|60000|160000|36.53|97.41|
|S and N|36000|96000|28.73|76.61|
|O|6000|16000|1.41|3.76|
|E|24000|60000|10.95|27.38|
|Mix|30000|80000|2.16|5.75|
|Rare report|0|4000|0.00|0.94|

Total 79.77 + 211.85 CPU h, with 30% reserve 379.11. O uses rare as timing proxy.

## How little the screens establish

Predictive pass of selected individual gates from the historical counts alone. The pilot is still required.

|Gate|Recorded hits|Predictive pass|
|---|---|---:|
|E1 shown|49/54|0.4664|
|E1 reference|50/54|0.3984|
|Mix added|48/52|0.6472|
|C8 inner reference|92/100|0.3236|
|C1 S1 miss|17/100|0.9618|
|C1 caught|100/100|0.7962|

## Initial shard packing

One stream and phase per shard. Fit times include 30% reserve. Split further on observed time and memory.

|Stream|Pilot shards|Max IDs|Declared shards|Max IDs|
|---|---:|---:|---:|---:|
|C1|1|6000|1|16000|
|C2|1|6000|2|8000|
|C3|1|6000|2|8000|
|C4|1|6000|1|16000|
|C5|1|6000|1|16000|
|C6|1|6000|2|8000|
|C7|1|6000|1|16000|
|C8|1|6000|1|16000|
|I8|1|6000|1|16000|
|C9|1|6000|1|16000|
|S1|1|6000|1|16000|
|S2|1|6000|2|8000|
|S3|1|6000|2|8000|
|S4|1|6000|1|16000|
|N1|1|6000|1|16000|
|N2|1|6000|2|8000|
|O|1|6000|1|16000|
|E1|1|12000|1|30000|
|E2|1|12000|2|15000|
|Mix|1|30000|1|80000|
|Rare|0|0|1|4000|

Initial allocation 20 pilot plus 28 declared shards.
