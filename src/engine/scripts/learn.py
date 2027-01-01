"""Army-neutral guide. Share the phase, mission and scoring text with roster PDFs."""
from chapters import *

def relay(p,top,leftgap,rightgap,red=3):
 # 1 inch bases and a 40 mm marker, drawn to the same scale.
 x=306;y=top+77;scale=20;r=scale/2;relay_radius=20/25.4*scale
 p.box(38,top,536,154,'#F0EDE5')
 p.items.append(('circle',x,y,relay_radius+3*scale,'#E9D9AF'))
 p.items.append(('circle',x,y,relay_radius,'#755422'))
 p.text(x,y+4,'R','Strong',12,WHITE,.5)
 for sign,letter,col,gap,count in [(-1,'A',p.b.ink,leftgap,3),(1,'B',p.b.accent,rightgap,red)]:
  cx=x+sign*(relay_radius+scale*gap+r)
  for n in range(count):
   cy=y+scale*(n-1)
   p.items.append(('circle',cx,cy,r-.4,col))
   p.text(cx,cy+3,letter+str(n+1),'Cap',10,WHITE,.5)
  start=x+sign*relay_radius;end=cx-sign*r
  p.line(start,y,end,y,col,1)
  p.text((start+end)/2,y-5,str(gap)+'"','Strong',10.2,col,.5)
  p.text(x+sign*184,top+20,'UNIT '+letter,'Cap',11,col,.5)
 p.text(x,top+19,'3" CONTROL RANGE','Cap',10,'#624A27',.5)
 p.text(49,top+142,'TOP VIEW    /    R = RELAY    /    MEASURE THE GAPS ON YOUR TABLE','Cond',10,MUTED)

def step(p,y,title,body,meta=''):
 p.bar(y,title,meta)
 return p.para(46,y+33,519,body,12.1)+15

def nxt(p,y,dest,text):
 assert y<=706,(p.dest,y)
 p.box(38,708,536,27,p.b.accent)
 p.text(50,726,text,'Strong',11.7,WHITE,0,480)
 p.text(517,726,'PAGE','Cap',10,WHITE,1)
 p.box(526,710,45,23,WHITE)
 p.target(559,726,26,dest)
 p.jump(38,708,536,27,dest)

def training(b):
 p=b.add('demo','Play your first round','First round','Start here   /   Two players or one person playing both sides   /   About 10 minutes')
 y=step(p,110,'Take the relay','Print page 40 or gather six paper circles (1" across), an inch ruler and a flat marker (40 mm across). Label three circles A1–A3 and three B1–B3. Each circle stands for one model. All three of the same letter form one unit and move together. A goes first, then B. Together their turns make one round.')
 y=step(p,y,'Set the table','Place the relay marker in the middle of an open table. On either side, line up three models touching as shown. Line up A2, the centre of the relay and B2. Leave 7" of clear space from each middle model’s nearest edge to the nearest edge of the relay. The gold area shows what counts for control.')
 relay(p,y,7,7);y+=166
 y=step(p,y,'How to win this drill','After B’s turn, count each side’s surviving models within 3" of the relay edge. Each contributes 1 Objective Control (OC). Higher OC wins 1 victory point (VP) and the drill. A tie scores neither side a point. This one-round goal and these profiles are teaching examples, separate from full missions.')
 y=p.para(40,y,531,'Use the printed dice first. Skip terrain, special rules and Battle-shock for this drill. For a replay, roll your own dice. Each survivor fires twice. Remove one model per failed save. A wiped-out unit cannot move, fire or claim control.',12.3,'Strong')+7
 p.jump(38,110,536,92,'tokens')
 nxt(p,y,'keys','Read the profile both units share')

 p=b.add('keys','Read a datasheet','First round','A datasheet gives a unit its numbers, weapons and special rules. Both sides use this one.')
 y=step(p,110,'Read the dice','D6 means one ordinary six-sided die. For 2D6 roll twice and add the results. For three separate attacks roll three times and keep each result separate. A target of 3+ means that 3, 4, 5 or 6 succeeds. The double quote symbol means inches.')
 def table(y,labels,values):
  w=536/len(labels)
  for i,(name,value) in enumerate(zip(labels,values)):
   x=38+i*w
   p.box(x,y,w,22,b.ink);p.text(x+w/2,y+15,name,'Cap',11,HONEY,.5,w-3)
   p.box(x,y+22,w,28,WHITE if i%2 else WHITE2);p.text(x+w/2,y+41,value,'Strong',13,b.ink,.5,w-3)
  return y+62
 y=table(y,['M','T','Sv','InSv','W','Ld','OC'],['6"','4','3+','None','1','6+','1'])
 y=p.para(40,y,530,'Each model can move (M) 6". Toughness (T) resists hits that could wound it. Its armour save (Sv) is 3+. It has no invulnerable save (InSv). Losing its only wound (W) removes it. Leadership (Ld) is the target for Battle-shock tests. OC determines control.',12.1)+15
 y=table(y,['Weapon','Range','Attacks','Skill','S','AP','D'],['Rifle','18"','2','BS 3+','5','-1','2'])
 y=table(y,['Weapon','Range','Attacks','Skill','S','AP','D'],['Blade','Melee','1','WS 3+','4','0','1'])
 y=p.para(40,y,530,'Each model carries both weapons. Ballistic Skill (BS) is the number to hit with a gun. Weapon Skill (WS) is the number to hit in close combat. Strength (S) is compared with Toughness. Armour Penetration (AP) modifies the armour roll. Damage (D) is the number of wounds lost on a failed save.',12.1)+14
 y=step(p,y,'Keep three totals separate','Army points buy your force before play. Command points (CP) pay for special moves called stratagems during play. Victory points decide the winner. Keep a pencil tally of CP for each side, starting at zero in this drill.')
 nxt(p,y,'first','Player A moves and fires')

 p=b.add('first','A reaches the relay','First round','Turn one    /    Command / Movement / Shooting / Charge / Fight')
 y=step(p,110,'1   Command     /     2   Movement','Both players gain 1 CP. All three A models move 6" straight towards B. Move them the same distance and keep the line together. A2 finishes 1" from the relay edge. All three A models are in range, so A now controls it 3–0. Wait until B finishes to score.')
 relay(p,y,1,7);y+=169
 y=step(p,y,'3   Shooting     /     Declare the attack','A chooses unit B as the target for all rifles. Check distance from each firing model to a visible enemy model, edge to edge. All three can see and reach B within 18". Each fires two shots, giving six attacks. Use these results in order.')
 for name,rolls,result in [('A hits','1   2   3   4   5   6','BS 3+ leaves four hits. Drop 1 and 2.'),('A wounds','2   3   4   6','S5 beats T4. Three rolls meet 3+.'),('B saves','2   4   5','AP -1 means 4+ saves. Only the 2 fails.')]:
  p.box(38,y,536,29,WHITE2)
  p.text(48,y+19,name,'Strong',11.9,b.ink);p.text(133,y+19,rolls,'Strong',11.9,b.accent);p.text(254,y+19,result,'Body',11.6,b.ink,0,310);y+=31
 y+=10
 y=step(p,y,'4   Charge     /     5   Fight','B removes B3 for the failed save. The rifle deals 2 damage, but B3 has only 1 wound. The spare point is lost. A chooses not to charge. No enemies are within 2" on this flat table, so nobody fights. End A’s turn. Each player still has 1 CP.')
 nxt(p,y,'reply','Player B responds, then check the score')

 p=b.add('reply','B contests the relay','First round','Turn two    /    Keep the same positions and leave B3 off the table.')
 y=step(p,110,'1   Command     /     2   Movement','Both players gain another CP, bringing each to 2. B still has two of its three models, above half its starting number, so no Battle-shock test is due. Move B1 and B2 straight towards A by 6". The opposing lines are now about 3.6" apart, outside the 2" Engagement Range.')
 relay(p,y,1,1,2);y+=166
 y=step(p,y,'3   Shooting','B chooses A. Two surviving models fire twice each. B rolls 1, 2, 4 and 6 to hit. The 4 and 6 hit, so B rolls two dice to wound. Results of 2 and 5 give one wound. A rolls a 4 to save. Subtract 1 for AP. The result of 3 meets Sv 3+, so nobody is removed.')
 y=step(p,y,'4   Charge     /     5   Fight','B declines to charge and neither side can fight. At the end of a phase and at turn end, check who controls the relay. Count models in range, including those on the marker. No model has moved away.')
 y=step(p,y,'Result     /     A wins 1 VP to 0','A has three models in range and B has two. A wins control 3–2 and scores the drill’s single VP. Neither side scores for leftover CP or the casualty itself. In a full game, check what the mission actually rewards and at what time.')
 nxt(p,y,'melee','Try a charge with two models')

 p=b.add('melee','Try close combat','First round','Separate exercise    /    Reset the table. Use only A2 and B2 with the same profiles.')
 y=step(p,110,'1   Declare, then roll','Place the two models 7" apart, nearest edge to nearest edge. Start A’s Charge phase with neither model having moved or fired. A declares a charge, then rolls 2D6. A 2 and a 4 total 6. B is too far away to select. The charge fails and A stays put.')
 y=step(p,y,'2   Reset and try a successful roll','Start the drill again. A rolls 3 and 4, totalling 7. B is within 12" and within the roll. Select B and move A straight ahead 7", stopping in base contact. The 2" Engagement Range does not reduce the roll needed to select B. A gains Fights First for the rest of this turn.')
 p.box(38,y,536,86,WHITE2)
 for x,lab,col in [(72,'A',b.ink),(274,'B',b.accent),(446,'A',b.ink),(478,'B',b.accent)]:
  p.items.append(('circle',x,y+34,16,col));p.text(x,y+38,lab,'Strong',12,WHITE,.5)
 p.line(88,y+34,258,y+34,b.ink);p.text(173,y+27,'7" gap','Strong',11,b.ink,.5)
 p.text(173,y+71,'BEFORE THE CHARGE','Cap',11,b.ink,.5);p.text(462,y+71,'AFTER A ROLL OF 7','Cap',11,b.ink,.5)
 y+=99
 y=step(p,y,'3   Fight with A','Pile-in moves bring fighters closer. These models already touch, so leave them there. A fights first and chooses a Normal fight. Its blade makes one attack. A rolls 4 to hit (needs 3+) and 5 to wound (S4 equals T4, so needs 4+). B saves with 3 because the blade has AP 0.')
 y=step(p,y,'4   B fights back','B survived and is still engaged. B chooses a Normal fight, rolls 3 to hit and 4 to wound. A rolls 2 to save and loses its last wound. Remove A. B can stay put during consolidation, the final movement step. This is why charging first does not guarantee winning the fight.')
 nxt(p,y,'build','Move on to a full game')

def keyword_reference(b):
 groups=[
 ('Abilities to Cleave',[
 ('Abilities and target tags','Square brackets identify weapon abilities. A keyword after a colon limits the effect to targets with that keyword. With a slash, either listed keyword qualifies. Check unit versus model wording.'),
 ('Duplicated abilities','Choose one instance, even if the numbers or target tags differ. For weapons, choose during Select Weapons. Scouts uses the shared distance or the limiting distance of a mixed unit.'),
 ('Anti-X Y+','Against a unit with keyword X, an unmodified wound roll of Y or higher is a critical wound. Anti-Vehicle 4+ triggers on a natural 4, 5 or 6 against a Vehicle.'),
 ('Assault','An unengaged unit that Advanced can use assault shooting. Select only Assault weapons. The unit cannot start an action for the rest of this phase. See 10.05.'),
 ('Blast / Blast X','At target selection, count full groups of five target models. Add one attack per group, or X per group for Blast X. Twelve models give Blast 2 four extra attacks. Check engagement restrictions.'),
 ('Cleave X','If this weapon directs every attack into one unit, add X attacks for each full five models in that target at selection. Splitting the weapon’s attacks forfeits the bonus.')]),
 ('Close-quarters to Extra Attacks',[
 ('Close-quarters','Engaged and did not Advance? Use 10.06. Ordinary models fire only these weapons at engaged enemies. Monsters and Vehicles normally suffer −1 to hit except with these weapons into their engagement. Blast still cannot shoot into it. No new action this phase. For other shooting, ordinary models choose these weapons or their other guns.'),
 ('Deadly Demise X','After emergency disembarkation, roll a D6 for the destroyed model. On a 6, each unit within 6" suffers X mortal wounds. Include friends and roll any random amount separately per unit.'),
 ('Deep Strike','If every model qualifies, an ingress move can place the unit anywhere more than 8" horizontally from every enemy unit, even in enemy deployment. Check mission timing and reserves first.'),
 ('Devastating Wounds','On a critical wound, end this attack sequence. After ordinary damage, deal mortal wounds equal to Damage. Only one model can be damaged by each such attack. Excess is lost.'),
 ('Extra Attacks','When fighting, select every weapon with this tag and also one other melee weapon if possible. The extra weapons use their own profiles.')]),
 ('Feel No Pain to Heavy',[
 ('Feel No Pain X+','Whenever this model would lose a wound, roll one D6 per wound. Each X+ prevents one loss. A Damage 3 attack can therefore require three rolls after the save.'),
 ('Fights First','Every model must qualify. Resolve eligible combats in the Fights First step under 12.04. Check the order of selection before moving models.'),
 ('Firing Deck X','When this Transport shoots in your Shooting phase, choose up to X passengers whose units have not already shot. Borrow one ranged weapon per model, excluding One Shot. The Transport uses them for its attacks. Embarked units cannot shoot again this turn.'),
 ('Hazardous','After the unit finishes shooting or fighting, roll one D6 per selected Hazardous weapon together. Each 1–2 causes one mortal wound, or three if every model is a Monster or Vehicle. See 06.03.'),
 ('Heavy','Add 1 to hit in your Shooting phase if your unit is unengaged, was not set up this turn and no model in it moved more than 3" this turn. Check the whole unit.')]),
 ('Hover to Leader',[
 ('Hover','When taking to the skies under 21.03, omit the usual 2" reduction to maximum distance. Check the other movement and landing restrictions as normal.'),
 ('Ignores Cover','The target cannot benefit from cover against this attack, even if another rule such as Stealth would grant it. Other protections still apply.'),
 ('Indirect Fire','Under 10.07 an unengaged unit that did not Advance may use indirect shooting. These weapons can target unseen units. The target gets cover and hits cannot be re-rolled. Natural 1–5 fails, reduced to 1–3 if stationary with a friendly unit seeing the target. No new action this phase.'),
 ('Infiltrators','If every model has it, deploy more than 8" horizontally from both the opposing deployment zone and all enemy units. Do not measure only to enemy models.'),
 ('Lance','Add 1 to wound for attacks with this weapon if the bearer’s unit made a charge move this turn. Declaring a failed charge is insufficient.'),
 ('Leader','During muster choose a permitted Bodyguard for this Leader. The formation counts as one unit. While Bodyguards survive, use their highest Toughness when targeted. See section 19.')]),
 ('Lethal Hits to Precision',[
 ('Lethal Hits','On a critical hit you may automatically wound. Taking this option skips the wound roll, so you cannot score a critical wound with that hit. You can decline and roll instead.'),
 ('Lone Operative','While unattached, the unit is invisible to enemy models beyond 12" and cannot be targeted by Indirect Fire from beyond that distance. Replace 12" with the printed distance if given.'),
 ('Melta X','If the target is within half range at target selection, add X to the weapon’s Damage for those attacks. A D6 Damage weapon with Melta 2 deals D6+2 at half range.'),
 ('One Shot','Each weapon can be selected once per battle. Returning a destroyed bearer does not restore a spent shot. A new unit added to the army has its own allowance.'),
 ('Pistol','Treat Pistol and Close-quarters identically for every rule. Older profiles can still use this label. See 24.07.'),
 ('Precision','At the start of Allocation Order the active player can choose one allocation group containing a Character visible to an attacking model. Use that group until these attacks finish or the group is destroyed.')]),
 ('Psychic to Support',[
 ('Psychic','For this attack you may ignore any or all BS, WS and hit-roll modifiers. The attack counts as psychic. Wounds lost to a Psychic ability also count as inflicted by a psychic attack.'),
 ('Rapid Fire X','If within half range at target selection, add X attacks. An A 2 profile with Rapid Fire 1 makes three attacks at half range.'),
 ('Scouts X','If every model qualifies, in the pre-battle step set the unit up from strategic reserves wholly inside your deployment zone or make a scout move from wholly inside it. A Dedicated Transport wholly inside may move instead if every passenger has Scouts.'),
 ('Scout move','Use the Scouts distance and normal movement procedure in section 03. Finish more than 8" horizontally from every enemy unit. For mixed 6" and 8" Scouts use 6" unless all share the longer option.'),
 ('Stealth','Every model must have the ability. The unit then has the benefit of cover against ranged attacks. Ignores Cover can remove that benefit.'),
 ('Support','Like Leader, select a permitted Bodyguard during muster. Normally a Bodyguard may receive one Leader and one Support. Check the datasheet and app first. Muster has a narrower attachment editor.')]),
 ('Super-heavy Walker to Twin-linked',[
 ('Super-heavy Walker','During normal, Advance and Fall Back moves, cross models other than Titanic models and move horizontally through terrain sections up to 4" tall. Before moving, you can grant the models Mobile for the move. If you do, roll one D6 afterwards. A 1 causes Battle-shock.'),
 ('Sustained Hits X','Each critical hit generates X extra hits. These additional hits are ordinary hits. Roll to wound for them separately from any original hit that automatically wounded.'),
 ('Torrent','The attack automatically hits. Without a hit roll it cannot roll a critical hit. You still roll to wound.'),
 ('Twin-linked','You may re-roll the wound roll. You cannot re-roll a die that was already re-rolled.')])]
 number=0
 for i,(title,entries) in enumerate(groups):
  f=Flow(b,'terms'+str(i),title,'Glossary','Core abilities   /   Tap any heading to open the corresponding Core Rules page.')
  for name,body in entries:
   number+=1
   pg=next(p for end,p in [(2,78),(6,79),(10,80),(15,81),(23,82),(27,83),(32,84),(38,85)] if number<=end)
   f.card(name,body,'24.%02d'%number,CORE+'#page='+str(pg),11.15)
 assert number==38
 f.card('Combining two abilities','A critical hit with Lethal Hits and Sustained Hits 1 can give one automatic wound and one extra hit. Roll to wound for that extra hit. Only an actual critical wound triggers Devastating Wounds.','Worked example')
 f=Flow(b,'keywordtags','Reading unit keywords','Glossary','Core Rules 02.05, 19, 21–23   /   Check faction and mission rules for additional uses.')
 for name,body in [
 ('Model, unit and faction','An attached unit has the keywords of its components. Individual models keep their own. A Psyker Leader makes the unit a Psyker target for Anti-Psyker. The other models do not each become Psykers. Singular and plural match.'),
 ('Character, Epic Hero, Battleline','Character matters for command and Precision. Epic Hero affects copies and enhancements. Battleline changes muster limits. Check whether a detachment grants a keyword and when the grant begins.'),
 ('Infantry, Mounted, Beasts and Swarm','These labels can govern movement, targeting or transport restrictions. Check terrain and capacity before moving. A named unit, regiment, mark or allegiance matters only when a rule refers to it.'),
 ('Monster, Vehicle, Walker and Titanic','Check close-quarters shooting and Hazardous. A Walker label alone does not grant Super-heavy Walker. Titanic affects movement and reactions. Check the exact Stratagem target.'),
 ('Transport and Dedicated Transport','Read capacity, exclusions and how many spaces each model takes. Include attached models. Check who starts aboard. Dedicated Transport matters for Scouts and muster limits.'),
 ('Smoke, Explosives and Grenades','Check Smokescreen or Explosives in the Core Stratagems. Having a keyword does not waive timing, eligibility, CP, distance or target requirements.')]:f.card(name,body,'Unit tags',CORE,11.2)
 f=Flow(b,'specialtags','Movement and ability tags','Glossary','Read the model’s actual profile and apply the specific exceptions in your mission.')
 for name,body in [
 ('Fly and Flying','For a normal, Advance, Fall Back or charge move, declare taking to the skies before moving. Reduce maximum distance by 2" unless Hover applies. Flying models ignore vertical distance and can pass through models and terrain. Check legal end positions.'),
 ('Aircraft','Use section 23 for special movement, shooting and engagement rules. Aircraft cannot declare charges. Only Flying units may charge them and their own melee attacks can target only Flying units.'),
 ('Mobile and Towering','Mobile affects movement through dense terrain. Towering can qualify for Plunging Fire at 12" or less. Against a visible unit with a ground-level model, improve BS by 1 if Towering and in that range or firing from terrain at least 3" high. Apply once.'),
 ('Aura','Measure from the source and check the required keywords. A source on the battlefield is in range of its own aura but must still qualify. Different auras can apply together. Identical copies apply only once.'),
 ('Wargear, Faction and Psychic','A wargear ability requires its item. Check army rules for faction ability access. Psyker is a keyword. Psychic marks attacks and abilities. Read caster restrictions on the actual datasheet.'),
 ('Where to look next','These pages cover the universal entries in section 24. Army-specific names, marks, detachment grants and unit abilities use their own documents. Follow the current official changes if the printed text differs.')]:f.card(name,body,'See sections 21–23',CORE,11.2)

def guide(path):
 r=dict(faction='Muster',title='How to play Warhammer 40,000',faction_id='GUIDE',units=[],palette=('#192838','#8D3827'),disposition='Choose one unlocked by your detachments')
 b=Book(r,ROOT)
 p=b.add('index','How to play','Start',kind='cover')
 p.box(0,0,612,310,b.ink)
 p.img({'asset':'gk0.jpg'},0,0,612,232,.5,.40)
 p.text(38,260,'MUSTER    /    WARHAMMER 40,000    •    11TH EDITION','Cap',13,HONEY)
 p.text(37,296,'How to play','Title',33,WHITE)
 p.para(38,332,536,'New to the game? Start on page 2 with six paper circles, a 40 mm marker and an inch ruler. Play both sides with the printed dice results. Then use the linked reference pages for your first full game.',14,'Story')
 rows=[('demo','01    Play your first round','Set up six tokens and take both turns'),('keys','02    Read a datasheet','Decode the numbers on a unit'),('melee','03    Try close combat','Charge, fight and strike back'),('build','04    Prepare an army','Points, attachments and equipment'),('turn','05    Play the phases','Both players’ jobs in a round'),('fire','06    Resolve attacks','Wounds, saves and damage'),('deployment','07    Set up a game','Event sequence and reserves'),('victory','08    Keep score','Command points and missions'),('missions','09    Find a mission','All five Force Dispositions'),('checklist','10    Play aids','Turn checklist, planner and score sheet'),('sources','11    Check a rule','Official links and scope'),('terms0','12    Keyword glossary','Core abilities 24.01–24.38 and unit tags')]
 for j,(key,title,desc) in enumerate(rows):
  y=398+28*j
  p.box(38,y,536,27,WHITE if j%2==0 else WHITE2)
  p.text(48,y+19,title,'Strong',12,b.ink);p.text(246,y+19,desc,'Body',11.6,MUTED);p.target(560,y+19,34,key);p.jump(38,y,536,27,key)
 p.text(38,744,'UNOFFICIAL PLAYER GUIDE    /    ANY ARMY    /    ONE-ON-ONE MATCHED PLAY','Cap',11.8,b.accent)
 training(b)
 f=Flow(b,'build','Before you play','Start','Bring two armies, datasheets, terrain, markers, dice, tokens and an inch tape measure.')
 f.card('Choose the game','Agree on a points limit and mission pack. One model is one miniature. A unit is the group that moves and fights together. Your army roster lists these units, their equipment, their cost and which models lead them. Use your faction’s datasheets for actual values.','Start together')
 f.table(['Format','Points','Detachment points','Enhancements','Copies per unit'],[['Incursion','1,000','2*','2','2'],['Strike Force','2,000','3','4','3']],[104,72,132,111,117],11)
 f.card('Pick detachments','Detachment points (DP) buy sets of rules, stratagems and enhancement options. Never repeat a detachment or combine mutually exclusive tags. *Incursion lets you select one 3 DP detachment on its own. Pick one unlocked Force Disposition for a pickup game. Record one for the entire event when using the Event Companion.','Core 25')
 f.card('Choose units and a Warlord','Double the copy limit for Battleline and Dedicated Transports. Take at most one of each Epic Hero. Choose an eligible Character from your own faction as Warlord. Check compulsory Warlords. At muster a Leader may join an eligible Bodyguard unit. Support must join one. Normally allow one of each per Bodyguard.','Check model counts')
 f.card('Pay for equipment and enhancements','One enhancement per unit, including a combined attached unit. Ordinary enhancements cannot repeat and require an eligible non-Epic Character. Upgrades can go on eligible non-Characters. A repeatable Upgrade may appear up to three times but uses one enhancement slot. Pay points for every copy. Respect one-per-army exceptions.','Check the bearer')
 f.card('Read both victory conditions','A battle round contains one turn for each player. Before deployment, tell each other which objectives you score for. Keep your own mission card visible. Agree on terrain boundaries and measure from bases or hulls as applicable.','Next • First full game','full')
 f=Flow(b,'full','Your first full game','Start','Use these links to move between the reference pages as you play.')
 f.card('1    Bring your army','In Muster, choose your faction and points limit. Select your units and detachments. Resolve any warnings, confirm equipment and attachments, then build a field manual. Bring the datasheets and rules for your selections. Tell your opponent who your Warlord is and what your army does.','See army setup • p. 7','build')
 f.card('2    Find your battlefield','For the event format in this guide, compare your two Force Dispositions. These are the battle plans unlocked by your detachments. Find the row showing both plans. Read each player’s mission and open the layout pages. Mark the objectives before placing armies.','Find your pairing • p. 21','missions')
 f.card('3    Set up in order','Use the setup sequence to choose sides, decide secondary missions, set aside reserves and deploy. Reserves are units waiting off the table. Check who goes first. Write down each player’s scoring times before taking a turn.','Follow deployment • p. 15','deployment')
 f.card('4    Take turns','Read each phase aloud. Give your opponent time to respond. Before spending CP, check the stratagem’s cost, timing, target and effect. Finish both turns before advancing the round. Keep the same first player each round.','Use the checklist • p. 34','checklist')
 f.card('5    Record the result','Count VP at each scoring window. At the end of round five, check end-of-battle awards, caps and painting points. Compare totals. Keep this sheet as your game record.','Open score sheet • p. 37','score')
 rules_chapters(b,r,{},[])
 f=Flow(b,'victory','How to win','Missions','Chapter Approved 2026–27   /   Warhammer Event Companion v1.4 singles')
 f.card('Primary missions','Find the opponent’s symbol on your own Force Disposition card. For example, Take and Hold against Purge the Foe gives you Immovable Object. They play Unstoppable Force. Score each side separately at the times printed on its card. Use the map chosen by the organiser or the specified random procedure.','Open the pairing chart','missions')
 f.card('Secondary missions','After deciding Attacker and Defender, secretly choose two Fixed cards or Tactical play, then reveal together. Fixed cards stay active. Tactical players draw two at each of their Command phase starts. Keep unscored cards unless discarded. Discard scored Tactical cards. At either turn end both players check eligible cards, active player first.','Open the cards','secondary')
 f.card('Command points pay for stratagems','Both players gain 1 Core CP each Command phase. Each may gain only 1 extra CP per battle round at this event, including Warlord bonuses and discards. Once per game at your Command phase end, spend 1 CP to replace an active Tactical card. After scoring at your turn end, you may discard one or more active Tactical cards for 1 CP.','CP do not count as VP')
 f.card('Total the score','Cap primary and secondary separately at 15 VP per round and 45 per game. Add end-of-battle awards outside the round limit, still inside the category limit. Each Fixed card caps at 20. Add 10 VP for a fully Battle Ready painted army. After five rounds the higher total wins. Equal totals are a draw.','100 VP maximum')
 f.card('Example','You have 22 primary VP after round 4 and earn 15 in round 5. Add a 5 VP end-of-battle award to reach 42. Add 33 secondary and 10 Battle Ready for 85 VP. The ledger is fillable. Add its columns by hand.','Open score sheet • p. 37','score')
 r['general']=True
 events(b,r,[])
 glossary(b)
 exercises(b,r)
 mapboard(b,r)
 logs(b,r,{})
 f=Flow(b,'sources','Check a rule','Reference','Independent learning aid   /   Use official updates, datasheets and your chosen mission pack.')
 f.card('Core Rules','Start here for the sequence, measurements, attack resolution and exceptions. Search by rule name if page numbers change.','Official PDF',CORE)
 f.card('Universal rules updates','Use updates alongside the core book. If an older datasheet uses different terminology, check the latest replacement wording.','Official PDF',asset('universal_rules'))
 f.card('Event Companion','Use pages 1–4 for the event sequence, CP, scoring and FAQs. Layouts begin on page 9. Event scoring is specific to this format. Casual missions, teams and narrative play can differ.','Official PDF',EVENT)
 f.card('Current downloads','Get the latest faction pack, FAQs and errata. Check current points and datasheets in the official app. This guide supplies examples and does not grant any army a particular unit, ability or disposition.','Warhammer Community','https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/')
 f.card('Your first rematch','Keep the same two armies. Change the layout or choose another unlocked disposition. Before you deploy, point to one place where you expect to score and one route your opponent could use to stop you.','Back to start','index')
 p=b.add('tokens','Practice pieces','Print','Print just this page at Actual Size (100%). Check the scale before cutting.')
 p.bar(115,'Six models','Cut along the outside edges    /    1 inch diameter')
 for row,(letter,col) in enumerate([('A',b.ink),('B',b.accent)]):
  for i in range(3):
   x=136+i*170;y=206+row*110
   p.items.append(('circle',x,y,36,col))
   p.items.append(('circle',x,y,32,WHITE))
   p.text(x,y+8,letter+str(i+1),'Strong',24,col,.5)
 p.bar(395,'The relay','40 mm diameter')
 p.items.append(('circle',136,492,20*72/25.4,'#755422'))
 p.items.append(('circle',136,492,20*72/25.4-4,WHITE))
 p.text(136,501,'R','Strong',27,'#755422',.5)
 p.para(229,456,322,'Check the distance between 0 and 1 below with a ruler. It should be exactly one inch (25.4 mm). If your printer resized the sheet, turn off Fit to page and reprint. Use these pieces only for the practice game.',12)
 p.bar(583,'Inches','Measure from the zero line')
 p.box(45,629,522,65,WHITE,LINE)
 for i in range(29):
  x=54+i*18
  p.line(x,637,x,637+(25 if i%4==0 else 16 if i%2==0 else 9),b.ink,1)
  if not i%4:p.text(x,682,str(i//4),'Strong',12,b.ink,.5)
 p.text(306,726,'RETURN TO PAGE 2    /    SET UP THE RELAY','Cap',12,b.accent,.5)
 p.jump(38,700,536,35,'demo')
 keyword_reference(b)
 b.render(path,[('Start','index'),('Phases','turn'),('Attack','fire'),('Setup','deployment'),('Missions','missions'),('Terms','terms0'),('Turn list','checklist'),('Score','score')])
if __name__=='__main__':guide(ROOT.parent/'learn.pdf')
