# Workouts

A home workout page. It says what to do today, takes each set with one tap, times the rest and picks the weights. It's built for a phone beside a bench, with PowerBlock Elite EXP dumbbells (2.3 to 22.7 kg), a foldable bench and a rowing machine.

- **In Desk:** the dashboard "Workouts", served by `.pi/serve.py` on port 8772. Every device shares one log, `log.json`, which isn't in git. After a change to `serve.py`, start the dashboard again. Changes to the page show on the next load.
- **Public copy:** https://gunba.github.io/home-dumbbell-guide/ (repo `gunba/home-dumbbell-guide`, branch main). It works the same, but keeps its own log in the browser. The repo is public too, so no bodyweight, medicines or other personal details go in it.

Everything is in `index.html`, so that a browser never mixes an old script with a new page: the styles, the plan (`LIFTS`, `SESSIONS`, `STAGES`, `RULES`, `FOOD`) and the code.

## The plan

Six lifting days and three rows a week, for as much muscle as possible by the end of 2027: build from January to August, lean out from September to November.

**One weight a day.** Nothing breaks a session up like changing the dumbbells halfway, least of all the small weights in the handles. So lifts are grouped by how strong people are at them, with [typical one-rep maxes](https://strengthlevel.com/strength-standards) and the weights lifted in the first week as the guide. That's why the wide row is on the leg day. Lifts that need very light dumbbells are swapped for ones that don't:

| Instead of | Does | Why it fits |
|---|---|---|
| Rear delt fly, lateral raise | Wide row on a 45° bench | The [highest or joint highest activity](https://www.acefitness.org/continuing-education/prosource/research-special-issue-2015/5320/dynamite-delts-ace-research-identifies-top-shoulder-exercises) of 10 exercises for the side and the back of the shoulder |
| Lateral raise | Bent-arm raise | Second highest for the side of the shoulder in the same study, with about twice the weight |
| One-arm triceps extension | Close-grip press | Triceps with the chest's help |
| Romanian deadlift on two legs | Staggered deadlift | One leg at a time, so that the weight for split squats is enough |

The same weight then means different numbers of reps, which is fine: [light and heavy sets build the same muscle](https://www.mdpi.com/2075-4663/9/2/32) when they end close to failure.

Chest & Back needs two weights, one place of the pin apart: the rows come first, then the presses with the pin one place lighter. The bench changes at most once in a day.

## How it picks the weights

- `weightsOn(day)` gives every lift of a day the same weight if it can. From last time's best set it predicts each lift's reps, and counts anything under 5 or over 20 as a misfit. The pin may move one place, once, if that helps a lot. The small weights never change within a day.
- The day goes up by as much as one place of the pin when every lift would still get 8 reps.
- Each lift has a starting weight (`start`): 13.6 kg for rows and legs, 9.1 kg for presses, raises and curls.
- The first set ever of a lift is as many reps as possible. Under 6 or over 14 on the day's first lift, or under 5 or over 25 on a later one, the page changes the weight for the rest of it. Only the first lift may change the small weights.
- + and - override all of that, and the lifts that follow use the same dumbbells.

## The rest timer

Android keeps a page running behind other apps only while it plays a sound of more than 5 seconds. So each rest is one recording: an inaudible hum, then the beep. It takes over the phone's sound, so music in another app pauses for the rest. Tested on Android 16 with Chrome 133.

## Photos

`.pi/tools/photo.js` makes the start and end photo of a lift with the image model, always with the same man, gear and light. `.pi/cut.py` lines them up and cuts them for `img/`. The originals and references are in `.pi/photos/`, which isn't in git.
