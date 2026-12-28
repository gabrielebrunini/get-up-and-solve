"""All words in the book. Doses carry a formula in seconds so the five-minute limit can be checked."""
import config as cfg

WEEKS = {1: "NOTICE", 2: "SPACE", 3: "SWAP", 4: "KEEP"}
WEEK_LINE = {
    1: "This week, notice when and why you reach for your phone.",
    2: "This week, put a little distance between you and your phone.",
    3: "This week, fill some of your scrolling time with something better.",
    4: "This week, find out which rules you want to keep.",
}


def week(d): return min(4, (d - 1) // 7 + 1)


def D(short, rule, why, how, move, where, level, good, steps, dose, secs, easier, harder, safety, title, instr, quip, cheer, qtitle, qinstr, menu=None):
    return dict(short=short, rule=rule, why=why, how=how, move=move, where=where, level=level, good=good, steps=steps, dose=dose, secs=secs, easier=easier, harder=harder, safety=safety, title=title, instr=instr, quip=quip, cheer=cheer, qtitle=qtitle, qinstr=qinstr, menu=menu)


Q_SCR = "Unscramble each word. Each one has only one answer."
Q_PYR = "Each brick is the sum of the two bricks below it. Fill in the empty bricks."
Q_TAN = "Only one line leads to the {goal}. Which one? Trace it with your eyes first, then check with a pencil."
Q_VOW = "The vowels are missing. Put A, E, I, O and U back to complete each word."
Q_FUT = "Write 1 to 4 once in every row and column. Each arrow points to the smaller number."
Q_BIN = "Put a sun or a moon in every empty square. Each row and column has three of each, and never three of the same in a row."
I_SUD6 = "Fill the grid so that every row, column and outlined box contains the numbers 1 to 6 once."
I_SUD9 = "Fill the grid so that every row, column and outlined box contains the numbers 1 to 9 once."
I_LAD = "Change one letter at a time to turn the top word into the bottom word. Each clue describes the missing word."
I_CODE = "Each letter in this message stands for a different letter. Fill in the letters you are given, then try the shortest words."
I_GRID = "Shade squares to reveal a picture. Each number is a group of shaded squares in that row or column. If there are two or more numbers, keep the groups in that order and leave at least one empty square between them."

DAYS = {
1: D("A phone-free meal",
     "Eat one meal today with your phone out of reach.",
     "When your phone is next to your plate, you pick it up without thinking. When it is in another room, you have to decide.",
     ["Choose the meal now. Breakfast counts.", "Put your phone in another room before you sit down."],
     "Chin Tucks and Shoulder Rolls", "Desk", "Easy", "neck and shoulders",
     ["Sit or stand tall. Look straight ahead.", "Slide your chin straight back, as if making a double chin. Hold for 3 seconds.", "Roll both shoulders up, back and down in slow circles."],
     "Do 8 chin tucks, then 12 shoulder rolls. Rest 15 seconds. Do 3 rounds.", "3*(8*4+12*3+15)",
     "Make each movement smaller.", "Hold each chin tuck for 5 seconds.",
     "Keep your eyes level. Stop if you feel dizzy or your arms tingle.",
     "The Way Out", "Start at the arrow at the top. Find the only path through the phone to the arrow at the bottom.",
     "Getting into a phone is easy. Getting out takes longer.", "One phone-free meal done. Good start.",
     "Offline Things", Q_SCR),
2: D("Fewer notifications",
     "Turn off all notifications except calls and messages.",
     "Every buzz feels urgent, even when it is only a sale on shoes. Fewer alerts mean fewer reasons to pick up your phone.",
     ["Open your phone's settings and search for \"Notifications\".", "Leave calls and messages on. Turn the rest off for today."],
     "Doorway Chest Opener", "Doorway", "Easy", "chest and front of shoulders",
     ["Stand in an open doorway.", "Rest your forearms on the frame, elbows just below shoulder height.", "Step one foot forward until you feel a light stretch across your chest."],
     "Hold for 35 seconds. Rest 10 seconds. Do 6, changing your front foot each time.", "6*(35+10)",
     "Take a smaller step, or lower your arms.", "Hold each stretch for 40 seconds.",
     "If the front of your shoulder pinches, lower your arms or stop.",
     "Peace and Quiet", "Find all 12 words. They can run in any direction, including backward.",
     "None of these words will ever send you a notification.", "Your phone is quieter now.",
     "Number Bricks", Q_PYR),
3: D("No feeds on waking",
     "Do not open any feeds for the first 15 minutes after you wake up.",
     "The first thing you look at can set the mood for your morning. Give yourself a few minutes before the world comes in.",
     ["Turn off the alarm, then put your phone face down.", "Drink some water, open the curtains and get dressed."],
     "Seated Cat-Cow", "Desk", "Easy", "your whole back",
     ["Sit near the front of a chair. Feet flat, hands on thighs.", "Breathe in. Tip your hips forward and lift your chest.", "Breathe out. Round your back and let your chin drop."],
     "Do 12 slow rounds. Rest 15 seconds. Do 3 sets.", "3*(12*7+15)",
     "Move only your upper back.", "Pause for one full breath in each position. Do 8 rounds per set.",
     "Move only as far as feels comfortable.",
     "Six by Six", I_SUD6,
     "If two numbers could fit in a square, move on and come back later.", "You started the day before your feed did.",
     "Loose Wires", Q_TAN),
4: D("A home for your phone",
     "Choose a home for your phone, away from where you usually sit.",
     "If your phone has no place of its own, it stays in your hand. A shelf by the front door works well.",
     ["Choose a spot at least ten steps from your favorite seat.", "Put your phone there whenever you are not using it."],
     "Wrist and Thumb Release", "Desk", "Easy", "hands, wrists and forearms",
     ["Hold one arm out in front of you. Make a soft fist.", "Open your hand wide. Spread your fingers and thumb.", "With your other hand, gently pull your fingers back toward you."],
     "Open and close 12 times, then hold the stretch for 20 seconds. Switch hands. Do 3 rounds.", "3*(2*(12*2+20)+10)",
     "Keep your elbow bent.", "Touch each finger to your thumb between rounds.",
     "Pull lightly. Stop if your fingers tingle.",
     "Ready to Go", "Join only the multiples of 3, in order: 3, 6, 9 and so on. Skip all other numbers. At a dot with a ring, lift your pencil and start again at the next multiple of 3. Some dots have more than one number.",
     "The extra numbers are only there to distract you.", "Your phone has its own place now.",
     "Never Needs Charging", Q_VOW),
5: D("One full conversation",
     "Put your phone away for one whole conversation.",
     "People can tell when they have only half your attention. Even a phone lying face down on the table can pull you away.",
     ["Put your phone in a bag or a drawer, not on the table.", "If you live alone, talk to a neighbor or a coworker."],
     "Chair-Back Long Stretch", "Living room", "Easy", "back, shoulders and legs",
     ["Stand behind a heavy chair. Rest both hands on its back.", "Walk your feet backward and push your hips away from the chair.", "Keep your knees soft. Lower your chest until your back feels long."],
     "Hold for 25 seconds. Walk back in and stand up slowly. Do 8.", "8*(25+10)",
     "Use a kitchen counter so you do not bend as far.", "Straighten your legs a little more, without locking your knees.",
     "Make sure the chair cannot slide. Push it against a wall if you need to.",
     "Table Talk", I_CODE,
     "One-letter words are a good place to start.", "Someone had your full attention today.",
     "Greater or Less", Q_FUT),
6: D("Look up while you wait",
     "The next time you have to wait, keep your phone in your pocket.",
     "Many quick checks start in a line, in an elevator or beside the kettle. Most of them are habit, not need.",
     ["Choose one wait: the bus, the Starbucks line or the microwave.", "Look around and find three things you had not noticed before."],
     "Five-Minute Phone-Free Walk", "Outdoors", "Easy", "legs, lungs and mood",
     ["Leave your phone at home, or keep it in a closed pocket.", "Walk at a brisk pace and let your arms swing.", "Look up and find one thing you have never noticed before."],
     "Walk for 2 to 3 minutes, then turn around and walk back. 5 minutes in total.", "300",
     "Walk indoors, up and down a hallway.", "Choose a route with a hill or some stairs.",
     "Choose a well-lit route and watch for traffic.",
     "The Other Half", "Complete the picture. Copy each line onto the empty side as if the dashed line were a mirror. Count the squares as you go.",
     "Wobbly lines are fine. Real leaves are not perfect either.", "You looked up today.",
     "Suns and Moons", Q_BIN),
7: D("Review your window",
     f"Review your phone-free window. Keep it, move it or make it shorter.",
     f"You chose a 30-minute window on page {cfg.START}. After a week, you know whether that time of day suits you.",
     ["If it worked on most days, keep it.", "If it did not, choose an easier time or a shorter window."],
     "Neck, Chest and Back Reset", "Living room", "Easy", "neck, chest and back",
     ["Roll both shoulders back slowly, 10 times.", "Rest your hands on your lower back. Lift your chest for three breaths.", "Hold a chair back and walk your feet away. Stretch for 20 seconds."],
     "Do steps 1 to 3 in order. Rest 10 seconds. Do 4 rounds.", "4*(25+15+20+10)",
     "Do 2 rounds.", "Lower your chest a little more in step 3 each round.",
     "In step 2, lift your chest without leaning back. In step 3, use a chair that cannot slide.",
     "Desk to Wish", I_LAD,
     "Stuck? Try working up from the bottom word.", "One week done. Great start.",
     "Tangled Chargers", Q_TAN),
8: D("Hide your top app",
     "Move the app you scroll most off your home screen.",
     "You do not have to delete it. When you have to look for it, you get a moment to change your mind.",
     ["Press and hold the icon, then drag it to your last screen.", "Put something less tempting in its place, such as the calculator."],
     "Standing Hip Stretch", "Living room", "Easy", "front of the hips after sitting",
     ["Stand behind a sturdy chair and hold its back.", "Take a long step back with one foot. Let that heel lift.", "Bend both knees a little and tuck your hips under."],
     "Hold for 30 seconds, then switch legs. Do 4 on each side.", "8*(30+5)",
     "Take a shorter step.", "Raise the arm on the same side as your back leg.",
     "You should feel this at the front of your hip, not in your lower back.",
     "Picture Grid 1", I_GRID,
     "Hint: you might fill it with coffee.", "Your home screen is calmer today.",
     "Around the House", Q_SCR),
9: D("Charge it across the room",
     "Tonight, charge your phone where you cannot reach it from bed.",
     "Late-night scrolling has no natural end. If your phone is across the room, it is much easier to stop.",
     ["Plug it in on the far side of the room or in the hallway.", "If you use it as an alarm, turn the volume up."],
     "Glute Bridge", "Living room", "Medium", "hips and backs of legs",
     ["Lie on your back with your knees bent and your feet flat.", "Breathe out, press your feet down and lift your hips.", "Stop when your shoulders, hips and knees line up. Lower slowly."],
     "Do 12 slow lifts. Rest 25 seconds. Do 3 sets.", "3*(12*5+25)",
     "Lift halfway. To stay off the floor, sit tall and squeeze your glutes 10 times.", "Pause for 3 seconds at the top.",
     "Lift with your hips. Do not arch your lower back.",
     "The Long Way Home", "Start at the arrow at the top. Find the only path to the arrow at the bottom.",
     "If you get stuck, try working backward from the exit.", "Your phone sleeps across the room tonight.",
     "Number Bricks", Q_PYR),
10: D("A 20-minute limit",
     "Set a 20-minute timer before you open the app you use most.",
     "It is easy to open an app for five minutes and stay for an hour. A timer reminds you to stop.",
     ["Use a kitchen timer or the timer on your phone.", "When it rings, finish the post you are on and close the app."],
     "Seated Upper Back Stretch", "Desk", "Easy", "upper back",
     ["Sit tall. Support the back of your head with both hands.", "Breathe out. Lean your upper back gently over the chair.", "Breathe in and sit tall again."],
     "Do 10 slow leans. Rest 15 seconds. Do 4 sets.", "4*(10*6+15)",
     "Cross your arms over your chest instead.", "Stay back for one full breath each time.",
     "Use a firm chair that will not tip or roll. Let your hands hold the weight of your head.",
     "About Time", "Find all 14 words. They run across, down and diagonally, but never backward.",
     "Want a challenge? Set a timer for ten minutes.", "You decided when to stop.",
     "Greater or Less", Q_FUT),
11: D("Gray screen after 8 p.m.",
     "Switch your phone screen to grayscale after 8 p.m.",
     "Apps use bright colors to hold your attention. In gray, they are much less tempting.",
     ["Open your phone's settings and search for \"Grayscale\" or \"Color Filters\".", "If you cannot find it, turn the brightness all the way down."],
     "Bird-Dog", "Living room", "Hard", "back, hips and balance",
     ["Kneel on all fours. Hands under shoulders, knees under hips.", "Slide one leg back and lift it to hip height.", "Reach the opposite arm forward. Hold for 3 seconds, then switch sides."],
     "Do 8 on each side. Rest 20 seconds. Do 3 sets.", "3*(16*5+20)",
     "Lift only your leg. To stay off the floor, stand with your hands on a wall.", "Hold each reach for 4 seconds.",
     "Keep your back flat and your hips level. If your hips tip, lift lower.",
     "Six by Six, Harder", I_SUD6,
     "You have fewer starting numbers than on Day 3.", "A calmer screen for a calmer evening.",
     "After Dark", Q_VOW),
12: D("One free evening hour",
     "Keep one full hour of your evening free of your phone.",
     "An hour can sound long, but it goes by quickly when you scroll. Tonight, use it for something you enjoy.",
     ["Choose the hour now. When it starts, put your phone away.", "Have a plan: a bath, a board game or this book."],
     "Distant Gaze and Head Turns", "Anywhere", "Easy", "eyes and neck",
     ["Stand by a window. Rest your eyes on something far away.", "Turn your head slowly to one side. Pause for a breath.", "Turn your head to the other side. Keep your shoulders down."],
     "Look into the distance for 40 seconds, then turn 6 times each way. Do 3 rounds.", "3*(40+12*5)",
     "Do it sitting down.", "Let your eyes move first and your head follow.",
     "Turn slowly. Stop if you feel dizzy.",
     "The Longer Evening", I_CODE,
     "Three-letter words are often THE, AND or YOU.", "You had a whole hour to yourself.",
     "Loose Threads", Q_TAN),
13: D("A phone-free lunch",
     "Have lunch without your phone.",
     "Lunch may be the only real break in your day. If you spend it scrolling, your mind does not get much of a rest.",
     ["Leave your phone at your desk or in your bag.", "If you can, eat somewhere other than where you work."],
     "Easy and Brisk Walk", "Outdoors", "Medium", "legs and lungs",
     ["Walk at an easy pace for about one minute.", "Speed up for 60 steps. You should still be able to talk.", "Slow down to an easy pace, then repeat."],
     "Walk 1 minute easy, then 60 steps brisk. Do 3 rounds, then finish with 30 easy seconds.", "3*(60+30)+30",
     "Keep the whole walk easy.", "Walk briskly for 90 steps instead of 60.",
     "Wear shoes that fit well, and slow down at crossings.",
     "Who Goes There?", "Join the dots in order from 1 to 61. At a dot with a ring, lift your pencil and continue from the next number. Some dots have two numbers.",
     "When you are done, give it an eye.", "You took a real lunch break.",
     "Suns and Moons", Q_BIN),
14: D("Stand up to scroll",
     "Stand up every time you scroll.",
     "You can scroll as much as you like today, as long as you are on your feet. You may find that you stop sooner.",
     ["Before you open an app, stand up.", "When you want to sit down again, put your phone away first."],
     "Stretch, Lean and March", "Living room", "Easy", "hips, upper back and legs",
     ["Hold a chair. Step one leg back and bend both knees. Switch.", "Sit. Support your head and lean gently back 5 times.", "Stand up and march in place for 20 steps."],
     "Hold step 1 for 25 seconds on each side. Then do steps 2 and 3. Do 3 rounds.", "3*(50+30+20)",
     "Do 2 rounds.", "Lift your knees higher when you march.",
     "Use a chair that will not slide or tip.",
     "Seat to Gold", I_LAD,
     "The clues are in order, from top to bottom.", "Two weeks done. You are almost halfway.",
     "Number Bricks", Q_PYR),
15: D("Bored? Do this first",
     "When you feel bored today, do something else before you scroll.",
     "Many people pick up their phone because they are bored. A small task is often enough to make the feeling pass.",
     ["Water a plant, sharpen a pencil or step outside for ten breaths.", "If you still want to scroll after that, go ahead."],
     "March and Reach", "Anywhere", "Medium", "legs, shoulders and energy",
     ["Stand tall with your feet under your hips.", "Lift one knee and reach the opposite arm up.", "Lower both, then switch sides. Keep a steady rhythm."],
     "March for 50 seconds. Rest 15 seconds. Do 4 rounds.", "4*(50+15)",
     "Keep your toes on the floor and lift only your heels.", "Lift each knee to hip height and pause for a second.",
     "Stand next to a wall if you feel unsteady.",
     "Picture Grid 2", I_GRID,
     "Hint: this animal comes when it wants to, not when you call.", "You are halfway through the 30 days.",
     "Better Than Bored", Q_SCR),
16: D("A phone-free bathroom",
     "Do not take your phone into the bathroom today.",
     "A two-minute visit can easily turn into twenty. Without your phone, it stays short.",
     ["Leave your phone in its home before you go.", "Keep a paperback or a puzzle book in there instead."],
     "Single-Leg Balance", "Living room", "Medium", "ankles, hips and balance",
     ["Stand behind a sturdy chair and hold its back.", "Shift your weight to one leg. Lift the other foot behind you.", "Loosen your grip until only your fingertips touch the chair."],
     "Hold for 25 seconds, then switch. Do 5 on each side.", "10*(25+5)",
     "Keep your back toes on the floor.", "Hold your hand just above the chair without touching it.",
     "Stay close enough to grab the chair. Clear the floor around you.",
     "Where Are the Phones?", "Work out where each person put their phone and what they did that evening. Use the grid to rule things out.",
     "Clues 1 and 4 are a good place to start.", "You saved yourself some time today.",
     "Loose Cables", Q_TAN),
17: D("News once a day",
     "Check the news only once today, for ten minutes.",
     "Most news does not change from one hour to the next. Checking once is usually enough to stay informed.",
     ["Choose a time now, but not in the hour before bed.", "Set a timer for ten minutes. Stop when it rings."],
     "Wall Push-Ups", "Anywhere", "Hard", "chest, arms and shoulders",
     ["Put your hands on a wall at shoulder height. Step back.", "Bend your elbows and bring your chest toward the wall.", "Breathe out and push back until your arms are straight."],
     "Do 12 push-ups. Rest 20 seconds. Do 4 sets.", "4*(12*4+20)",
     "Stand closer to the wall.", "Take 3 seconds to lower yourself toward the wall.",
     "Keep your body in one straight line. Wear shoes that grip.",
     "Hot off the Press", "Find all 16 words. They can run in any direction, including backward.",
     "This is one set of headlines you can finish.", "You know the news, and that is enough.",
     "Suns and Moons", Q_BIN),
18: D("Unfollow what annoys you",
     "Mute or unfollow up to ten accounts that put you in a bad mood.",
     "You would not pay for a magazine that annoyed you every day. You do not have to follow one, either.",
     ["Scroll through your feed once and look for posts that annoy you.", "If you do not want to unfollow someone, mute them instead."],
     "Sit-to-Stand", "Anywhere", "Hard", "legs and hips",
     ["Sit near the front of a sturdy chair. Feet flat, hip-width apart.", "Reach your arms forward, lean and push through your feet.", "Stand tall. Then sit back down slowly."],
     "Do 10. Rest 20 seconds. Do 4 sets.", "4*(10*5+20)",
     "Push off the seat with your hands.", "Take 3 seconds to sit down each time.",
     "Put the chair against a wall. Point your knees the same way as your toes.",
     "The Rabbit Hole", "Start at the arrow at the top. Find the only path to the arrow at the bottom.",
     "This is the largest maze in the book. Take your time.", "Your feed is a little friendlier now.",
     "Make Some Noise", Q_VOW),
19: D("A phone-free dinner",
     "Keep your phone away during dinner and for ten minutes after it.",
     "Dinner often ends when someone picks up a phone. Ten more minutes leave room for one more story.",
     ["Put every phone away before the food is served.", "After dinner, wash the dishes, make tea or keep talking."],
     "Lying Heel Taps", "Living room", "Medium", "stomach muscles",
     ["Lie on your back. Point your arms up. Lift your knees over your hips.", "Slowly lower one heel until it taps the floor.", "Bring that leg back up. Switch legs."],
     "Do 8 taps on each side. Rest 20 seconds. Do 3 sets.", "3*(16*4+20)",
     "Keep one foot on the floor. To stay off the floor, sit and lift one knee at a time.", "Reach the opposite arm overhead as your heel goes down.",
     "Keep your lower back on the floor, and keep breathing.",
     "Nine by Nine", I_SUD9,
     "Start with the row, column or box that has the most numbers.", "Dinner had your full attention.",
     "On the Dinner Table", Q_SCR),
20: D("Call someone",
     "Call one person instead of looking at what they post.",
     "A post can show you what someone had for lunch. A call can tell you how they really are.",
     ["Choose someone you have not talked to this month.", "If they do not answer, leave a voice message."],
     "Calf Raises and Ankle Circles", "Anywhere", "Easy", "calves and ankles",
     ["Stand tall behind a chair and hold its back.", "Rise onto your toes, then lower your heels slowly.", "Lift one foot behind you and draw slow circles with your toes."],
     "Do 12 raises, then 6 circles each way with each foot. Do 3 rounds.", "3*(12*3+24*2+12)",
     "Sit down for both parts.", "Pause for 2 seconds at the top of each raise.",
     "Hold on to the chair the whole time.",
     "Old Friends", I_CODE,
     "Solve it, then follow its advice.", "You heard a real voice today.",
     "Greater or Less", Q_FUT),
21: D("One hour, no screens",
     "Spend one hour of the day with no screens at all.",
     "Put away the laptop and turn off the TV, too. It is easier to notice the day when nothing is glowing at you.",
     ["Choose an hour when you do not have to work.", "Decide what you will do before the hour begins."],
     "March, Push and Stand", "Living room", "Medium", "legs, chest and arms",
     ["March in place for 20 steps, reaching one arm up each time.", "Do 8 push-ups against a wall.", "Stand up from a chair and sit back down, 6 times."],
     "Do steps 1 to 3 in order. Rest 15 seconds. Do 3 rounds.", "3*(20+8*4+6*5+15)",
     "Do 2 rounds and rest longer.", "Do every push-up and every sit more slowly.",
     "Push the chair against a wall so it cannot slide.",
     "Three-Line Doodles", "Each box has three lines. Add your own lines to turn them into a picture, then give each picture a title.",
     "Some ideas: a cat, a boat or your boss on a Monday.", "Three weeks done. Only nine days to go.",
     "Number Bricks", Q_PYR),
22: D("A phone-free place",
     "Choose one place at home where you will no longer use your phone.",
     "A rule is easy to forget. A place reminds you of it every time you sit down there.",
     ["Pick one: the table, the bed, the couch or the bathtub.", "Tell the people you live with, and ask them to join you."],
     "Table Plank", "Living room", "Hard", "stomach, shoulders and back",
     ["Put your hands on a sturdy table, shoulder-width apart.", "Walk your feet back and rise onto your toes.", "Hold your body in one straight line, from head to heels. Breathe."],
     "Hold for 30 seconds. Rest 15 seconds. Do 6.", "6*(30+15)",
     "Put your hands on a wall instead.", "Halfway through each hold, lift one foot an inch.",
     "Use a sturdy table that will not slide. Push it against a wall if you can. If your hips sag, step closer.",
     "Picture Grid 3", I_GRID,
     "Hint: birds live in it, and it gives you shade.", "One place at home is now phone-free.",
     "Phone-Free Places", Q_VOW),
23: D("The ten-minute wait",
     "When you want to scroll, wait ten minutes first.",
     "The urge to check your phone often fades after a few minutes. Waiting lets you find out if you really want to.",
     ["Look at the time, then do something else for ten minutes.", "After that, choose again. Either answer is fine."],
     "Standing Knee to Elbow", "Anywhere", "Medium", "waist, hips and balance",
     ["Stand tall. Bend your elbows and hold your hands up.", "Lift one knee and bring the opposite elbow toward it.", "Stand tall again, then switch sides."],
     "Keep going for 50 seconds. Rest 15 seconds. Do 4 rounds.", "4*(50+15)",
     "Do it sitting down and touch your hand to your knee.", "Balance for a second on each side.",
     "Turn from your upper back. Stay near a wall if you feel unsteady.",
     "Going in Circles", "Start at the arrow. Find the only path to the star in the middle.",
     "This maze should take you about ten minutes.", "You waited, and then you chose.",
     "Suns and Moons", Q_BIN),
24: D("One social media slot",
     "Use your social media apps only once today, for 15 minutes.",
     "Twenty short visits can add up to a whole evening. One planned visit has a clear beginning and end.",
     ["Choose the time now. After lunch works well.", "Outside that time, tell yourself \"later\"."],
     "Side Bend and Torso Twist", "Anywhere", "Easy", "sides and middle back",
     ["Stand tall. Reach one arm up.", "Lean gently to the other side. Hold for 10 seconds.", "Cross your arms on your chest. Turn slowly left and right."],
     "Do 2 side bends on each side, then 10 slow turns. Do 4 rounds.", "4*(4*10+10*3)",
     "Do both parts sitting down.", "Reach a little farther each time you breathe out.",
     "Keep your hips facing forward, and move slowly.",
     "Share the Stage", I_LAD,
     "This time the words have five letters.", "One visit was enough today.",
     "Greater or Less", Q_FUT),
25: D("Delete unused apps",
     "Delete up to ten apps you no longer use.",
     "Apps you never open still fill your screen and send you alerts. With fewer of them, your phone is easier to ignore.",
     ["Start with games you finished and stores you used once.", "If you miss an app, you can download it again."],
     "Supported Split Squat", "Living room", "Hard", "thighs and hips",
     ["Hold a chair back. Put one foot forward and one foot back.", "Bend both knees and lower yourself straight down.", "Push through your front foot to stand up again."],
     "Do 8 on each leg. Rest 20 seconds. Do 3 sets.", "3*(16*4+20)",
     "Go down only a few inches.", "Take 3 seconds to go down.",
     "If your knees hurt, stop. Do slow sit-to-stands from a chair instead.",
     "Nine by Nine, Harder", I_SUD9,
     "You have fewer starting numbers than on Day 19.", "Your phone is a little simpler now.",
     "Animal Names", Q_SCR),
26: D("Four hours, needs only",
     "For four hours today, use your phone only for things you need.",
     "Calls, maps, tickets and messages are fine. Social media, videos and news can wait.",
     ["Choose the four hours now. A weekend morning is a good time.", "Each time you pick up your phone, ask yourself what you need."],
     "Hip Circles and Seated Hip Stretch", "Living room", "Easy", "hips",
     ["Put your hands on your hips. Draw slow circles with your hips.", "Sit down. Rest one ankle on the opposite knee.", "Sit tall and lean forward a little. Hold for 30 seconds."],
     "Do 6 circles each way, then stretch each side. Do 3 rounds.", "3*(12*2.5+70)",
     "Keep both feet on the floor and just lean forward.", "Lean a little farther, with your back straight.",
     "You should feel this in your hip. If your knee hurts, stop.",
     "Four Walkers", "Four people went for a walk at four different times. Work out when each one walked and what each one saw.",
     "This is the hardest logic puzzle in the book.", "Four hours, and only what you needed.",
     "Crossed Lines", Q_TAN),
27: D("A screen-free start",
     "Spend the first 30 minutes of your day without screens.",
     "On Day 3 you waited 15 minutes. Half an hour gives you time for a quiet breakfast.",
     ["Tonight, set out what you need: a mug, your clothes, this book.", "Use a clock, not your phone, to check the time."],
     "Reach, Hinge and Rise", "Anywhere", "Medium", "hips and backs of legs",
     ["Stand tall and reach both arms up.", "Push your hips back and slide your hands down your thighs.", "Push your feet into the floor and stand up again."],
     "Do 10 slow rounds. Rest 15 seconds. Do 4 sets.", "4*(10*6+15)",
     "Bend forward only a few inches.", "Pause for 2 seconds at the bottom.",
     "Bend at your hips and keep your back flat. Keep your knees soft.",
     "The Other Wing", "Complete the moth. Copy each line onto the empty side as if the dashed line were a mirror. Count the squares as you go.",
     "Moths find bright screens hard to resist, too.", "The first half hour was all yours.",
     "Number Bricks", Q_PYR),
28: D("Choose three rules to keep",
     "Choose the three rules you want to keep.",
     "Three rules you follow are better than thirty you forget. Choose the ones that felt easy, not the ones that sound good.",
     [], "Legs, Calves and Sides", "Living room", "Medium", "legs, calves and sides",
     ["Stand up from a chair and sit back down, 10 times.", "Hold the chair back. Rise onto your toes 12 times.", "Reach one arm up and lean sideways for 10 seconds. Switch."],
     "Do steps 1 to 3 in order. Do 3 rounds.", "3*(10*4+12*3+20)",
     "Do 2 rounds.", "Take 3 seconds to sit down each time.",
     "Push the chair against a wall for step 1.",
     "What Stays", "Find all 16 words. They can run in any direction. Then read the unused letters from the top to find a message.",
     "The message uses the first 28 letters. Ignore any letters after that.", "You have your three rules.",
     "Greater or Less", Q_FUT,
     menu=["Phone-free meals", "People-only alerts", "No feeds on waking", "A home for my phone", "Charge across the room", "One phone-free hour", "Gray after 8 p.m.", "Stand up to scroll", "Ten-minute wait", "One social media slot"]),
29: D("Live by your three rules",
     "Follow your three rules today, from morning to night.",
     "Think of today as a test. If a rule is hard to follow today, it will be hard next month, too.",
     ["Say your three rules out loud at breakfast.", "Tonight, replace any rule that did not work."],
     "Your Three Favorite Moves", "Anywhere", "Medium", "whatever you enjoy most",
     ["Stretch: shoulder rolls, a chest lift or a side bend.", "Strengthen: wall push-ups, sit-to-stands or calf raises.", "Move: march in place or walk around the room."],
     "Do each for 1 minute, with 20 seconds of rest. Then repeat your favorite.", "3*(60+20)+60",
     "Do each one for 30 seconds.", "Choose the move you find hardest.",
     "Choose moves that felt good the first time. Skip any that hurt.",
     "Found Time", "Each letter in this message stands for a different letter. This time you get only two of them. Try the shortest words first.",
     "This is the hardest code in the book.", "One day to go.",
     "Suns and Moons", Q_BIN),
30: D("Write down your rules",
     "Finish the book and write down the three rules you are keeping.",
     "There is no rule for Day 31. From tomorrow, you follow your own.",
     ["Take your victory walk first.", f"Then turn to page {cfg.KEEPERS} and check off the rules you are keeping."],
     "Five-Minute Victory Walk", "Outdoors", "Easy", "your whole body",
     ["Leave your phone behind. Walk at a pace you enjoy.", "Halfway, stop and look up at a tall tree or building.", "At the end, raise both arms and celebrate."],
     "Walk for 5 minutes in total.", "300",
     "Walk indoors and celebrate in the kitchen.", "Take a longer way home.",
     "Watch for traffic.",
     "The View from Here", "Join the multiples of 4 in order: 4, 8, 12 and so on. Then join the numbers that end in 5: 5, 15, 25 and so on. Skip the rest. At a dot with a ring, lift your pencil. Some dots have two numbers.",
     "Color it in when you are done.", "You finished all 30 days. Congratulations.",
     "On the Trail", Q_VOW),
}

GOALS = {3: "lamp", 7: "phone", 12: "kite", 16: "plug", 26: "boat"}
CHECKS = ("Rule followed", "Movement done", "Brain Break done", "Phone-free window kept")
GRID_KEY = ("Example.", "The clue 2 1 means two shaded squares, a gap, then one shaded square.")

COPYRIGHT = [
    "Copyright © {year} {author}. All rights reserved.",
    "No part of this book may be copied or shared without written permission from the author, except for short quotes in a review. You may copy pages for your own use at home.",
    "First edition. Independently published.",
]
SAFETY_TITLE = "Before You Move"
SAFETY = [
    "This book offers general information and entertainment. It is not medical advice, and it does not diagnose or treat any condition.",
    "Talk to a doctor or another qualified professional before you start if you are pregnant, have an injury, have trouble with balance, have had recent surgery or have any medical condition.",
    "Move slowly, breathe normally and stay in a range that feels comfortable. A light stretch is fine. **Stop right away if you feel sharp pain, dizziness, chest pain, numbness or shortness of breath**, and get medical help if you need it.",
    "Use a sturdy chair that will not slide, roll or tip. Clear the floor around you. Wear shoes that grip, or go barefoot on a dry floor.",
    "You choose what to do and how far to go. The author and publisher are not responsible for injury or loss that comes from using this book.",
]

CONTENTS_TITLE = "Contents"
CONTENTS_START = "Start here"
CONTENTS_END = "At the back"
CONTENTS_NOTE = "Each day has three pages: the rule and the movement break, the Brain Break, and the check-in."

WELCOME_TITLE = "Welcome"
WELCOME = [
    "Do you ever pick up your phone to check one thing and look up forty minutes later? This book is for you. It will not ask you to give up your phone. It gives you something better to do with part of that time.",
    "It is made for adults. The puzzles get harder as you go. The movement breaks are short, but they will wake you up.",
    "Each day has three pages:",
]
WELCOME_PARTS = [
    ("1", "One rule and one movement break", "A small phone rule for the day and a five-minute exercise."),
    ("2", "One Brain Break", "A puzzle or a drawing to do when you would normally scroll."),
    ("3", "One minute to check in", "Four boxes to check, plus a short bonus puzzle called a Quick Break."),
]
WELCOME_NEED = ("You need", "A pencil, an eraser, a sturdy chair, a sturdy table, a wall, a doorway and a clock or timer.")
WELCOME_RULES = [
    ("Before Day 1,", f"choose a 30-minute phone-free window on page {cfg.START}. You will try to keep it every day."),
    ("Short on time?", "Most days take 15 to 25 minutes in total, and you can split them up. On a busy day, do only the movement break and the Quick Break."),
    ("Missed a day?", "Just continue with the next one. Nothing in this book is dated."),
    ("Stuck on a puzzle?", f"The answers start on page {cfg.SOLUTIONS}."),
    ("Too easy or too hard?", "Every movement has an easier and a harder version. Puzzles with more stars are harder."),
]
WELCOME_CARE = "If your phone use feels out of control, or if you often feel worried or low, please talk to a doctor or another health professional. This book cannot replace that kind of help."

HOW_TITLE = "How the 30 Days Work"
HOW_INTRO = "Start on any date and do the days in order. Here is the whole plan."
HOW_STEPS = [
    ("1", "Set your starting line", f"Before Day 1, turn to page {cfg.START}. Choose your phone-free window and a home for your phone."),
    ("2", "Read the rule", "Each morning, read the rule for the day. It lasts for that day only, unless you decide to keep it."),
    ("3", "Do the movement break", "Follow the three drawings. It takes about five minutes. Use the Easier or Harder version if you need to."),
    ("4", "Solve the Brain Break", "Do it when you would normally scroll. If you get stuck, take a break and come back to it."),
    ("5", "Check in", "In the evening, check the boxes and circle how you felt. If you want more, try the Quick Break."),
    ("6", "Keep what works", f"On Day 30, turn to page {cfg.KEEPERS} and choose the three rules you will keep."),
]
HOW_LEVELS = [
    ("Easy", "Gentle stretching or light movement."),
    ("Medium", "You will feel your muscles or your balance working."),
    ("Hard", "The most demanding exercises in the book. You still need no equipment."),
]
HOW_END = "You only do steps 1 and 6 once. Repeat steps 2 to 5 every day."

DAY_TITLE = "What One Day Looks Like"
DAY_INTRO = "You can do the parts in any order. This plan works well for most people."
DAY_BLOCKS = [
    ("In the morning", "Read the rule for the day. If it is about waking up, read it the night before."),
    ("During a break", "Do the five-minute movement break. Follow the drawings from 1 to 3."),
    ("When you usually scroll", "Put your phone in its home. Take a pencil and start the Brain Break."),
    ("In the evening", "Fill in the check-in page. Then try the Quick Break if you want one more puzzle."),
]
DAY_NOTE = "You do not need an app, an account or a perfect record. All you need is this book and a pencil."
DAY_WEEKS = [
    ("Week 1, Notice", "Days 1 to 7. Notice when and why you reach for your phone."),
    ("Week 2, Space", "Days 8 to 14. Put some distance between you and your phone."),
    ("Week 3, Swap", "Days 15 to 21. Do something better with the time."),
    ("Week 4, Keep", "Days 22 to 30. Choose the three rules you want to keep."),
]
DAY_TRY = ("Do this now", f"Turn to page {cfg.START} and choose your phone-free window.")

START_TITLE = "Your Starting Line"
START_INTRO = "Fill in this page before Day 1. It takes about two minutes."
START = [
    ("My 30-minute phone-free window", "Choose one. You can change it later.", ["First thing in the morning", "At lunch", "Right after work", "At dinner", "Before bed", "From ____ to ____"]),
    ("My phone's home", "This is where it stays when you are not using it.", ["A shelf by the door", "The kitchen counter", "A drawer", "A bowl or basket", "Another room", "Other: ____________"]),
    ("When I scroll most", "Choose up to three.", ["When I wake up", "When I am waiting", "Between tasks", "In the bathroom", "While I watch TV", "When I am tired", "When I am bored", "When I should be asleep"]),
]
START_BASE = ("My screen time now", "To find it, search for \"screen time\" in your phone's settings. A guess is fine.", "Daily average: ____ h ____ m")
START_END = "There is no good or bad number. You will compare it on Day 30."

SWAP_TITLE = "Instead of Scrolling"
SWAP_INTRO = "Here are twenty things you can do in about five minutes. Check off the ones you try."
SWAPS = ["Water a plant", "Sharpen your pencils", "Stretch in a doorway", "Make a cup of tea", "Fold ten pieces of laundry", "Write a postcard to a friend",
         "Watch the street from a window", "Tidy one drawer", "Dance to one song", "Pet a cat or a dog", "Step outside and take ten slow breaths", "Wash the dishes in the sink",
         "Read two pages of a book", "Lay out your clothes for tomorrow", "Draw something on your desk", "Walk to the end of the street and back", "Peel and eat an orange", "Hum a song you know by heart",
         "Play a round of solitaire with real cards", "Lie down, close your eyes and rest"]

SOL_TITLE = "Solutions"

KEEP_TITLE = "Day 31 and After"
KEEP_INTRO = "The 30 days are over. Decide here what you want to keep."
KEEP_PICK = ("My three rules", "Choose three.")
KEEP_MENU = ["Phone-free meals", "People-only alerts", "No feeds on waking", "A home for my phone", "Charge across the room", "One phone-free hour a day", "Gray screen after 8 p.m.", "Stand up to scroll", "The ten-minute wait", "News once a day", "One social media slot a day", "A phone-free place at home"]
KEEP_MOVE = ("How I will keep moving", "Choose as many as you like.")
KEEP_MOVES = ["Five minutes on most days", "A walk without my phone", "A stretch after sitting", "One exercise each morning"]
KEEP_LINE = ("My screen time", f"Copy your first number from page {cfg.START}.", "Before Day 1", "Now")
KEEP_WORTH = ("What changed for me", ["I reach for my phone less", "I found an exercise I like", "I have calmer evenings", "I enjoy puzzles on paper"])
KEEP_END = "Did your screen time go up? That happens. Choose any day in this book and start again there."

TRACK_TITLE = "My Next 30 Days"
TRACK_INTRO = "Write down your three rules. Every day, check one box for each rule you follow."
TRACK_RULES = ["Rule 1", "Rule 2", "Rule 3"]
TRACK_END = "After 30 days, the rule that was hardest was: "

CLOSE_TITLE = "Congratulations"
CLOSE = [
    "You have finished all 30 days. You tried 30 phone rules, moved your body and solved puzzles with a pencil instead of a screen. That takes patience. Be proud of yourself.",
    "I hope you found an exercise you enjoy and a rule that gives you calmer evenings.",
    "You will still use your phone, and that is fine. The goal was never to give it up. The goal was to notice when you reach for it and to have something better to do.",
    "Keep this book nearby. You can repeat a movement break, finish a puzzle you skipped or start again at Day 1 whenever you like.",
    "If this book helped you, please consider leaving a short, honest review. It helps other readers decide if it is right for them.",
]
CLOSE_SIGN = "Thank you for spending these 30 days with me."
BLURB_TITLE = "30 five-minute moves. 60 puzzles and doodles. No journaling."
