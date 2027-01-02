# Workouts

A home workout page. It says what to do today, takes each set with one tap, times the rest and picks the weights. It's built for a phone beside a bench, with PowerBlock Elite EXP dumbbells (2.3 to 22.7 kg), a foldable bench and a rowing machine.

- **In Desk:** the dashboard "Workouts", served by `.pi/serve.py` on port 8772. Every device shares one log, `log.json`, which isn't in git. After a change to `serve.py`, start the dashboard again. Changes to the page show on the next load.
- **Public copy:** https://gunba.github.io/home-dumbbell-guide/ (repo `gunba/home-dumbbell-guide`, branch main). It works the same, but keeps its own log in the browser. The repo is public too, so no bodyweight, medicines or other personal details go in it.

Everything is in `index.html`, so that a browser never mixes an old script with a new page: the styles, the plan (`LIFTS`, `SESSIONS`, `STAGES`, `RULES`, `FOOD`) and the code.

## The plan

Six short lifting days, and a 45-minute row every day, for as much muscle as possible by the end of 2027: build from January to August, lean out from September to November.

| Days | Session | Lifts |
|---|---|---|
| Mon, Thu | Chest & Shoulders | Incline press, wide row, bench press |
| Tue, Fri | Shoulders & Arms | Overhead press, close-grip press, bent-arm raise, curl |
| Wed, Sat | Back & Squats | Chest-supported row, one-arm row, squat to bench |
| Sun | Weigh in | Only the row |

**No leg day.** It's the day that gets skipped, and the rowing machine already trains the same muscles: [men who had rowed for years](https://pubmed.ncbi.nlm.nih.gov/20039055/) had 13% more thigh muscle and 27% bigger abs than untrained men of the same age. Rowing is light work for the legs, though, so one simple squat stays. Nothing in the plan bends over without support, as [time on the rowing machine](https://pubmed.ncbi.nlm.nih.gov/25257230/) is already one of the main risks for a rower's lower back.

**One weight a day.** Nothing breaks a session up like changing the dumbbells halfway, least of all the small weights in the handles. So lifts are grouped by how strong people are at them, with [typical one-rep maxes](https://strengthlevel.com/strength-standards) and the weights lifted in the first week as the guide. That's why the wide row is on the chest day: it needs far less weight than the other rows. Lifts that need very light dumbbells are swapped for ones that don't:

| Instead of | Does | Why it fits |
|---|---|---|
| Rear delt fly, lateral raise | Wide row on a 45° bench | The [highest or joint highest activity](https://www.acefitness.org/continuing-education/prosource/research-special-issue-2015/5320/dynamite-delts-ace-research-identifies-top-shoulder-exercises) of 10 exercises for the side and the back of the shoulder |
| Lateral raise | Bent-arm raise | Second highest for the side of the shoulder in the same study, with about twice the weight |
| One-arm triceps extension | Close-grip press | Triceps with the chest's help |

The same weight then means different numbers of reps, which is fine: [light and heavy sets build the same muscle](https://www.mdpi.com/2075-4663/9/2/32) when they end close to failure.

The bench changes at most once in a day.

## How it picks the weights

- `weightsOn(day)` gives every lift of a day the same weight if it can. From last time's best set it predicts each lift's reps, and counts anything under 5 or over 20 as a misfit. The pin may move one place, once, if that helps a lot. The small weights never change within a day.
- The day goes up by as much as one place of the pin when every lift would still get 8 reps.
- Each lift has a starting weight (`start`): 13.6 kg for the back day, 9.1 kg for the others.
- The first set ever of a lift is as many reps as possible. Under 6 or over 14 on the day's first lift, or under 5 or over 25 on a later one, the page changes the weight for the rest of it. Only the first lift may change the small weights.
- + and - override all of that, and the lifts that follow use the same dumbbells. Tapping a set that's already logged lets + and - correct its weight.

## The rest timer

Android keeps a page running behind other apps only while it plays a sound of more than 5 seconds. So each rest is one recording: an inaudible hum, then the beep. It takes over the phone's sound, so music in another app pauses for the rest. Tested on Android 16 with Chrome 133.

## Photos

`.pi/tools/photo.js` makes the start and end photo of a lift with the image model, always with the same man, gear and light. `.pi/cut.py` lines them up and cuts them for `img/`. The originals and references are in `.pi/photos/`, which isn't in git.
