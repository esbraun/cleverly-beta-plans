function Get-PassChance([int]$n,[double]$p) {
 $term=[Math]::Pow(1-$p,$n)
 $sum=$term
 for($k=1; $k -le [Math]::Floor(.1*$n); $k++){$term*=(($n-$k+1)/$k)*$p/(1-$p);$sum+=$term}
 "$n $p pass $sum miss $(1-$sum)"
}
foreach($n in 49,53,55){foreach($prob in (3/176),(10/183),.02,.05,.10,.15,.20){ Get-PassChance $n $prob }}
foreach($prob in .001,.005,.01){1-[math]::Pow(1-$prob,60)}
1-[math]::Pow(.05,60/200)
