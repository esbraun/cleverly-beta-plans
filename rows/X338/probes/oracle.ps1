# Law F, S1. Integrate W,L, both treatment paths. True nuisance, held score.
function Get-Expit([double] $value) { 1/(1+[Math]::Exp(-$value)) }
foreach($bound in 0.000001,0.08) {
    $mean=0.0; $second=0.0; $mass=0.0
    foreach($w in -1,0,1) {
        $effect=0.0
        foreach($a in 0,1) {
            $sign=2*$a-1
            $p=Get-Expit (-0.2+0.6*$w+0.8*$a)
            $g=Get-Expit ($sign*(0.65+0.6*$w))
            $q=0.0; $m2=0.0
            foreach($l in 0,1) {
                $pl=if($l){$p}else{1-$p}
                $y=Get-Expit (-0.2+0.7*$w+0.9*$a+0.6*$l)
                $g2=$g*(Get-Expit ($sign*(0.65+0.6*$w+0.6*$l)))
                $q+=$pl*$y; $m2+=$pl*$y*$y
                $second+=$pl*$y*(1-$y)*$g2/[Math]::Pow([Math]::Max($bound,$g2),2)/3
                $mass+=$pl*[Math]::Max(0.0,1-$g2/$bound)/3
            }
            $second+=($m2-$q*$q)*$g/[Math]::Pow([Math]::Max($bound,$g),2)/3
            $effect+=$sign*$q
        }
        $mean+=$effect/3; $second+=$effect*$effect/3
    }
    $se=[Math]::Sqrt(($second-$mean*$mean)/3200)
    if($bound -lt 0.08){$full=$se}
    "$bound truth $mean oracle SE $se ratio $($se/$full) mass $mass"
}
