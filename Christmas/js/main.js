// Plays the entrance animation (skipped with ?video) and scales the 1920x1080 board to any screen.
if(!/video/.test(location.search)){document.getElementById('stage').classList.add('intro');}
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);const st=document.getElementById('stage');
  document.body.style.width=innerWidth+'px';document.body.style.height=innerHeight+'px';
  st.style.transformOrigin='0 0';st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`;}
addEventListener('resize',fit);fit();
