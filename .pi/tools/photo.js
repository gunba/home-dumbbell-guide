// Make matching start and end photos of an exercise, with the image model on the ChatGPT plan. Runs up to four at once. Then .pi/cut.py cuts them for the page.
// Each picture is saved as .pi/photos/raw/NAME.png. "from" names pictures to copy the man, the gear or the pose from: ref/NAME or raw/NAME, without the extension.
// Say which face of each block the camera sees, or the dumbbells come out turned the wrong way.
// args: {"jobs":[{"name":"ohp","prompt":"what each half shows","from":["ref/man","ref/pb3"],"single":false}]}
const ROOT = folder + "/.pi/photos/";
const LOOK = "Photorealistic studio photograph for a premium strength-training app. The background and the floor are one seamless near-black, hex 0d0b09, with no horizon line, no gradient, no backdrop edge and no visible studio. "
  + "One large soft key light from the upper left and a thin warm rim light from behind, so that the whole body and the equipment stand out clearly from the black. Natural skin, sharp focus, true proportions, correct anatomy, five fingers on each hand.";
const MAN = "The athlete is the man in the first reference photo, the same man in every picture: mid-30s, short dark-brown hair, short trimmed beard, lean and muscular but natural, in a plain charcoal sleeveless training top, plain black shorts that end above the knee, short black socks and plain black flat trainers. Calm, neutral face.";
const GEAR = "His dumbbells are PowerBlock adjustable dumbbells as in the reference photo: compact black rectangular blocks made of thin stacked plates, with the handle inside the block. His hand goes inside the block and holds that handle, so the block surrounds his fist. Never round or hexagonal dumbbells. When a bench is mentioned, it is the slim black foldable bench of the reference photo, and otherwise there is no bench. No readable words, logos or numbers anywhere.";
const PAIR = "Make one wide image with an aspect ratio of exactly 2:1. It holds two square photographs side by side, taken by the same fixed camera at the same height, distance and scale: the left square is the start of the movement and the right square is the end of it. He and the equipment are centred in each square, at the same place and the same size in both, with a clear margin of black on every side, so that nothing touches an edge or crosses the middle. There is no line, border or gap between the squares. No arrows, labels or words.";
const quote = s => "'" + s.replaceAll("'", "'\\''") + "'";
await tools.bash({ command: "mkdir -p " + ROOT + "raw", description: "Make the picture folder" });
const paint = async job => {
  const refs = [];
  for (const name of job.from ?? []) {
    const { data, mimeType, error } = await tools.read({ path: ROOT + name + (name.startsWith("ref/") ? ".jpg" : ".png"), description: "Load " + name + " as a reference" });
    if (!data) return job.name + ": can't read " + name + (error ? ", " + error : "");
    refs.push({ type: "image", data, mimeType });
  }
  const prompt = [LOOK, job.noMan ? "" : MAN, job.noGear ? "" : GEAR, job.single ? job.single === true ? "One square image, 1:1." : job.single : PAIR, job.prompt].filter(Boolean).join(" ");
  const result = await models.generateImages({ provider: "openai-codex", id: job.model ?? "gpt-image-2.5-sunburst" }, { input: [{ type: "text", text: prompt }, ...refs] });
  const picture = result.output?.find(block => block.type === "image");
  if (!picture) return job.name + ": " + (result.errorMessage ?? "no picture came back");
  const file = ROOT + "raw/" + job.name;
  await tools.write({ path: file + ".b64", content: picture.data, description: "Save " + job.name });
  const done = await tools.bash({ command: "base64 -d " + quote(file + ".b64") + " > " + quote(file + ".in") + " && magick " + quote(file + ".in") + " " + quote(file + ".png") + " && rm " + quote(file + ".b64") + " " + quote(file + ".in") + " && magick identify -format '%wx%h' " + quote(file + ".png"), description: "Convert " + job.name });
  return job.name + ": " + (done.output ?? done.error);
};
return Promise.all(args.jobs.map(job => paint(job).catch(error => job.name + ": " + error.message)));
