# AnodizedOS: prompt and greeting of the terminal; read at the end of /etc/bash.bashrc.
# A PS1 of your own in ~/.bashrc wins. No greeting: touch ~/.hushlogin
[ -n "$BASH_VERSION" ] && [ -z "$__ao_geladen" ] || return 0; __ao_geladen=1   # once, also when ~/.bashrc reads /etc/bash.bashrc again
# bash makes the prompt itself, no program is started for it: folder, git branch, how long the command took, a red arrow after an error
__ao_start() { [ -n "$COMP_LINE" ] || : "${__ao_t:=$EPOCHSECONDS}"; }
__ao_prompt() {
 local e=$? d=$PWD c=34 g= h= r='\[\e[0m\]' b= t= n
 if [ -z "$__ao_ok" ]; then case $PS1 in *debian_chroot*) __ao_ok=1;; *) trap - DEBUG; PROMPT_COMMAND=${PROMPT_COMMAND/__ao_prompt/}; return $e;; esac; fi   # not the prompt of Debian: the owner made one
 if [ -n "$__ao_t" ]; then n=$((EPOCHSECONDS - __ao_t)); if [ $n -ge 60 ]; then t="$((n / 60))m$((n % 60))s "; elif [ $n -ge 5 ]; then t="${n}s "; fi; fi
 while [ -n "$d" ]; do [ -e "$d/.git" ] && { h=$d/.git; break; }; d=${d%/*}; done
 if [ -n "$h" ]; then
  [ -f "$h" ] && { read -r _ h < "$h"; [ "${h#/}" = "$h" ] && h=$d/$h; }   # a worktree: .git is a file that names the folder
  { read -r b < "$h/HEAD"; } 2>/dev/null; case $b in "ref: refs/heads/"*) b=${b#ref: refs/heads/};; *) b=${b:0:7};; esac; b=${b//[\\\$\`]/}; [ -n "$b" ] && b="$b "
 fi
 [ -n "$SSH_CONNECTION" ] && g='\[\e[90m\]\u@\h '; [ $EUID = 0 ] && g='\[\e[1;31m\]root '; [ $e = 0 ] || c=31
 PS1="$g\[\e[1;34m\]\w $r\[\e[35m\]$b\[\e[90m\]$t\[\e[1;${c}m\]❯$r "
 case $TERM in linux) PS1=${PS1//❯/>};; xterm*) PS1="\[\e]0;\w\a\]$PS1";; esac; __ao_t=; return $e
}
PROMPT_DIRTRIM=3; PROMPT_COMMAND=__ao_prompt; trap __ao_start DEBUG
__ao_groet() {
 local s k R TV TK TN TM TD TZ d=/usr/share/anodizedos; . $d/weetje.sh; . $d/team.sh; IFS= read -rd '' s < $d/begroeting.jsonc; s=${s#*$'\n'}   # without the comment on line 1, fastfetch does not take it from its input
 for k in mac koeling leeftijd vechter maat; do
  __ao_weetje $k; if [ -n "$R" ]; then s=${s//"<$k>"/$R}; elif [ $k = mac ]; then s=${s/' from <mac>'/}; else R=${s#*"<$k>"}; s=${s%"<$k>"*}; s=${s%$'\n'*}$'\n'${R#*$'\n'}; fi
 done
 fastfetch -c - <<< "$s" 2>/dev/null; unset -f __ao_weetje __ao_nu __ao_team __ao_kaart; unset __ao_b __ao_u
}
# the greeting: in a new terminal window only, not over ssh, not in a shell inside a shell, not in a narrow window
if [ -z "$SSH_CONNECTION" ] && [ ! -e ~/.hushlogin ] && { read -r __ao_p < /proc/$PPID/comm; } 2>/dev/null && [ "$__ao_p" = xfce4-terminal ] && __ao_smal=$(tput cols) && [ "$__ao_smal" -ge 80 ]; then [ "$__ao_smal" -lt 90 ] || __ao_smal=; __ao_groet; fi; unset __ao_p __ao_smal; unset -f __ao_groet
