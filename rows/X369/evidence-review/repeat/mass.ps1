$random=[Random]::new(369)
foreach ($j in 101,10001,1000001) {
 foreach ($heavy in [math]::Sqrt($j),2) {
  $m=($j+1)/2
  $n=$j-$m
  $t=$m-1+$heavy
  $truth=.04*(($heavy*$heavy+$m-1)/($t*$t)+1/$n)
  $sum=@(0.,0.)
  $counts=@(0,0)
  $max=0.0
  for($i=0;$i -lt 3000;$i++){
   $h=[int]($random.NextDouble() -lt .2)
   # Gaussian approximation to light counts only
   $r=[math]::Sqrt(-2*[math]::Log($random.NextDouble()))
   $a=2*[math]::PI*$random.NextDouble()
   $x=[math]::Round(.2*$n+.4*[math]::Sqrt($n)*$r*[math]::Cos($a))
   $y=[math]::Round(.2*$n+.4*[math]::Sqrt($n)*$r*[math]::Sin($a))
   $p=($heavy*$h+$x)/$t
   $dh=.5*$heavy*($p-$h)/($t-$heavy)
   $d0=.5*$p/($t-1)
   $d1=.5*($p-1)/($t-1)
   $ss=$dh*$dh+$x*$d1*$d1+($n-$x)*$d0*$d0+.25*$y*(1-$y/$n)/[math]::Pow($n-1,2)
   $ds=$dh+$x*$d1+($n-$x)*$d0
   $sum[$h]+=(1-1/$j)*($ss-$ds*$ds/$j)/$truth
   $counts[$h]++
   $max=[math]::Max($max,$j*($dh*$dh*[math]::Pow(1-$m*($t-$heavy)/($t*($m-1)),2)+($ss-$dh*$dh)*[math]::Pow(1-$m*($t-1)/($t*($m-1)),2)))
  }
  "{0} {1:F2} {2:F4} {3:F4} {4:E2}" -f $j,$heavy,($sum[0]/$counts[0]),($sum[1]/$counts[1]),$max
 }
}

