// The cue clock follows the whole dialogue track, even across cuts.
export function prepareLayer(layer, cues) {
  if (!cues) return;
  if (!Array.isArray(cues.mouthCues) || !layer.folder) throw Error('Expected Rhubarb mouthCues and a pose folder');
  let end=0;
  for (const cue of cues.mouthCues) {
    if (!/^[A-HX]$/.test(cue.value) || !Number.isFinite(cue.start) ||
        !Number.isFinite(cue.end) || cue.start<end || cue.end<=cue.start)
      throw Error('Invalid or overlapping mouth cue');
    end=cue.end;
  }
  layer.cues=cues.mouthCues;
  layer.cursor=0;
}
export function framePath(layer, localTime, globalTime) {
  if (layer.cues) {
    const time=globalTime-(layer.offsetSeconds??0);
    while (layer.cues[layer.cursor]?.end<=time) layer.cursor++;
    const cue=layer.cues[layer.cursor];
    const pose=cue && time>=cue.start ? cue.value : 'X';
    return layer.folder+'/'+pose+'.png';
  }
  const n=Math.floor(localTime*(layer.fps??12)), count=layer.files.length;
  return layer.files[layer.loop===false ? Math.min(n,count-1) : n%count];
}
