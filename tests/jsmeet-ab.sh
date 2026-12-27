#!/bin/bash
# jsmeet-ab.sh SHELL-A SHELL-B [FILTER] [ROUNDS] [OPTIONS...]: run tests/jsmeet.js with two JS shells in turn (A B A B ...) on this machine, print the best ms per item and B/A
A=$1; B=$2; F=${3:-.}; N=${4:-3}; shift 4; D=$(mktemp -d); H=$(dirname "$(readlink -f "$0")")
for ((i=0;i<N;i++)); do $A "$@" $H/jsmeet.js "$F" 1 >> $D/a || exit 1; $B "$@" $H/jsmeet.js "$F" 1 >> $D/b || exit 1; done
awk 'FNR==1{f++} $1=="TOTAL"||$1=="GEOMEAN"||NF!=2{next} {if(!((f,$1) in m)||$2<m[f,$1])m[f,$1]=$2; if(f==1&&!($1 in s)){s[$1]=1;o[++n]=$1}} END{for(i=1;i<=n;i++){k=o[i];a=m[1,k];b=m[2,k];printf "%-22s %8.1f %8.1f  %.2f\n",k,a,b,b/a;x+=a;y+=b;g+=log(b/a)} printf "%-22s %8.1f %8.1f  %.2f  (geomean %.3f)\n","TOTAL",x,y,y/x,exp(g/n)}' $D/a $D/b; rm -r $D
