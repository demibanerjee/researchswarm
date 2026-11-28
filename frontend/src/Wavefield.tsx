import {useEffect,useRef} from 'react'
export default function Wavefield(){
 const ref=useRef<HTMLCanvasElement>(null)
 useEffect(()=>{
  const canvas=ref.current
  if(!canvas)return
  const ctx=canvas.getContext('2d')
  if(!ctx)return
  const motion=window.matchMedia('(prefers-reduced-motion: reduce)')
  let frame=0,t=0
  function draw(){
   if(!canvas||!ctx)return
   const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(window.devicePixelRatio||1,2)
   if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)}
   ctx.setTransform(d,0,0,d,0,0);ctx.clearRect(0,0,w,h)
   const g=ctx.createLinearGradient(0,0,w,0)
   g.addColorStop(0,'rgba(66,133,244,0)');g.addColorStop(.26,'rgba(66,133,244,.45)');g.addColorStop(.57,'rgba(124,77,255,.32)');g.addColorStop(.8,'rgba(0,155,166,.45)');g.addColorStop(1,'rgba(0,155,166,0)')
   ctx.strokeStyle=g;ctx.lineWidth=.9
   for(let j=0;j<41;j++){
    const z=(j-20)/20;ctx.beginPath()
    for(let i=0;i<=160;i++){
     const u=i/160,x=w*(.03+.94*u),env=Math.pow(Math.sin(Math.PI*u),.85)
     const y=h/2+env*(z*h*.27+h*.12*Math.sin(10*u+t+z*2.6)+h*.067*Math.sin(19*u-t*.7+z*3))
     if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y)
    }ctx.stroke()
   }
   if(!motion.matches){t+=.012;frame=requestAnimationFrame(draw)}
  }
  const restart=()=>{cancelAnimationFrame(frame);draw()}
  const observer=new ResizeObserver(restart);observer.observe(canvas)
  motion.addEventListener('change',restart);draw()
  return()=>{cancelAnimationFrame(frame);observer.disconnect();motion.removeEventListener('change',restart)}
 },[])
 return <canvas ref={ref} className="wavefield" role="img" aria-label="Conceptual animated optical interference-inspired wavefield"/>
}
