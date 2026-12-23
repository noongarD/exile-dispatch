(function(root){
'use strict';
/* Suggested order for a finished tree: always walk to the closest goal (notable, keystone, jewel socket) next. */
function buildPath(start,chosen,neighbours,isGoal){
 const done=new Set([start]),left=new Set(chosen),steps=[];
 left.delete(start);
 while(left.size){
  const queue=[...done],from=new Map(queue.map(n=>[n,null])),found=[];
  let goal=null;
  for(let q=0;q<queue.length&&goal===null;q++)for(const next of neighbours(queue[q])){
   if(from.has(next)||!left.has(next))continue;
   from.set(next,queue[q]);queue.push(next);found.push(next);
   if(isGoal(next)){goal=next;break}
  }
  const leg=[];
  if(goal===null)leg.push(...found);
  else for(let n=goal;!done.has(n);n=from.get(n))leg.unshift(n);
  if(!leg.length)break;
  for(const node of leg){done.add(node);left.delete(node);steps.push({node,goal})}
 }
 return steps;
}
if(typeof module!=='undefined')module.exports=buildPath;else root.buildPath=buildPath;
})(this);
