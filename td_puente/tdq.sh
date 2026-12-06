#!/bin/bash
# uso: tdq.sh archivo.py -> lo ejecuta en TD y muestra q_out.txt
D=/c/td_puente
rm -f $D/q_out.txt; cp "$1" $D/cmd.py
for i in $(seq 1 60); do sleep 0.5; [ -f $D/q_out.txt ] && break; done
cat $D/q_out.txt 2>/dev/null || echo "(sin respuesta)"
