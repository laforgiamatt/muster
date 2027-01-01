"""Shared 11th Edition chapters and reusable, interactive game sheets."""
from layout import *
import json
URL=json.loads((ROOT/'references/sources.json').read_text(encoding='utf8'))['urls']
def asset(fragment):return next(v for k,v in URL.items() if fragment in k)
CORE=asset('new40k_core')
EVENT=asset('event_companion')
def rules_chapters(b,r,calc,choices):
    units=r['units']
    f=Flow(b,'learn','Your first turn','Training','Keep a tape measure, six-sided dice, tokens and a copy of the mission beside the board.')
    f.card('Set the battlefield','Agree on the mission, map and terrain boundaries. Identify home, central and expansion objectives. Read the primary for each side. Record when each scores. Choose attachments at muster. Declare embarkation and reserves before deployment. Set up using the chosen mission sequence.','Before deployment',EVENT)
    f.card('What am I rolling?', 'D6 means one six-sided die. Add the results for 2D6. For D3, halve a D6 and round up. A 4+ means four or higher. Apply a re-roll before modifiers. Re-roll a die only once. A roll-off uses one die each, repeating ties.','Dice and modifiers',CORE+'#page=8')
    f.card('Who controls the marker?', 'Check at each phase end and turn end before other effects due then. Add the OC of models within the terrain objective itself. For a point outside terrain, use a 40 mm marker and count models within 3" horizontally of its edge and 5" vertically. Higher OC wins. Ties are neutral unless secured.', 'Core 14',CORE+'#page=52')
    f.card('Count the models in range','Three models with OC 2 bring six. Five models with OC 1 bring five. Move one OC 2 model out of range and the first side now has only four. Control can change at the next check. A movement ability alone does not trigger a new check.', 'Worked example')
    f.card('Read a profile','M gives movement in inches. T is Toughness. Sv and InSv are armour and invulnerable saves. W counts wounds, Ld sets the Leadership test target and OC is Objective Control. Each weapon has its own attacks (A), skill (BS or WS), Strength (S), armour penetration (AP) and Damage (D).','Unit and weapon keys')
    f=Flow(b,'turn','A battle round','Training','A round contains two player turns. Both armies take part in the Fight phase.')
    f.card('Command','Resolve start effects, including Tactical draws. Both players gain 1 Core CP each Command phase. Test your units already Battle-shocked or at half Starting Strength or less, including reserves. A unit that started as one model compares remaining wounds to starting wounds. Roll 2D6 against the best Ld. Pass on equal or higher to recover. Failure means Battle-shock. Lose OC, stop actions and forgo friendly Stratagems targeting that unit. Resolve Command abilities, then end effects and scoring.', '01    /    Test and score',CORE+'#page=30')
    f.card('Movement','Choose a move for each unit, including reserves. Remain Stationary, move normally up to M, Advance up to M+D6, Fall Back up to M, disembark or enter by ingress as allowed. One Normal move per phase. Advancing and Falling Back normally prevent shooting, charging and actions.', '02    /    Position',CORE+'#page=32')
    f.card('Shooting','Finish start effects. Choose an eligible unit and declare weapons and targets. Measure from each firing model and check sight. Choose one profile per weapon. For each non-Monster, non-Vehicle model, choose Close-quarters weapons or other guns. Check special shooting types. Resolve every target and check Hazardous before moving to the next unit.', '03    /    Declare targets',CORE+'#page=34')
    f.card('Charge','Declare once per eligible unengaged unit within 12" of an enemy. Roll 2D6. Choose targets within both the modified roll and 12". Never subtract Engagement Range. If charging, move each model closer to a target, within 1" and engaged if possible. End coherent, engaging all targets and no other enemies. A successful charge grants Fights First until turn end.', '04    /    Close distance',CORE+'#page=36')
    f.card('Fight','Pile in, turn player first. Alternate eligible Fights First units, starting with that player. Continue alternating other fighters, rechecking priority. Each eligible unit fights once. Choose Normal or Overrun when selected. Use one melee weapon per model unless allowed more. Consolidate after all fights, turn player first.', '05    /    Both players',CORE+'#page=40')
    f=Flow(b,'fire','From hit to damage','Training','Pool attacks against one unit with matching BS/WS, S, AP, D, abilities and modifiers.')
    f.card('Roll to hit and wound','Roll A dice per weapon. Meet BS for a ranged hit or WS to hit in melee. Roll one D6 per hit to wound using the table. For both rolls a natural 1 fails and a natural 6 is normally critical. Re-roll before modifiers. Cap net roll modifiers at +1 or -1. Characteristic changes are separate.', 'Core 04-06',CORE+'#page=18')
    f.table(['Strength versus Toughness','Double or more','Higher','Equal','Lower','Half or less'],[['Wound on a D6','2+','3+','4+','5+','6+']],[169,91,70,57,69,80],11.5)
    f.card('Save in order','The defender groups by W, Sv and InSv. Each Character is a separate group. Allocate non-Characters first, then Characters, wounded groups first within each type, subject to Precision. Roll all saves together, one D6 per wound. Resolve lowest first. Pick a wounded model in the current group if possible. One roll succeeds if it meets InSv or if roll plus signed AP meets Sv. A natural 1 fails.','One roll per wound')
    f.card('Apply damage','On failure the attacker rolls any random Damage. A failed save costs D wounds. At zero wounds destroy the model. Excess ordinary damage is lost. Mortal wounds bypass saves and normally spill over. Take any permitted Feel No Pain per wound. When an attack triggers Deadly Demise, finish the attacking unit’s attacks before resolving it and removing the model.', 'Resolve one attack at a time')
    f.card('Six shots into armour','A BS 3+ weapon rolls 1, 2, 3, 4, 5 and 6. Four hit. S5 into T4 needs 3+. Wound rolls of 2, 3, 4 and 6 give three wounds. Against Sv 3+ and AP -1 the defender needs 4+. Saves of 2, 4 and 5 leave one failure. Damage 2 removes two wounds from the chosen model, up to its remaining W.', 'No other modifiers')
    f=Flow(b,'ground','Ground and reserves','Training','Agree on terrain before choosing deployment zones. Measure actual gaps for large bases.')
    for title,body in [
        ('Bases and coherency','Measure between nearest base edges. Use the closest point of a Frame model under 17.02. Track one point of the base during each straight segment. Multi-model units need one group, a neighbour within 2" for each model and all pairs within 9" horizontally. Both allow 5" vertically. Engagement Range is 2" horizontally and 5" vertically.'),
        ('Terrain and movement','All models may pass through Exposed and Light features. Infantry, Beasts, Swarms and Mobile models can pass horizontally through Dense features. Others can cross Dense sections up to 2" high horizontally. Count climbs and descents against movement. Check upper floors under 13.06. Solid blocks sight through enclosed Dense gaps up to 3" above ground.'),
        ('Visibility and cover','Check actual sight. If every sight line crosses a Light or Dense area, sight is blocked. Ignore areas containing either model for this test. Infantry, Beasts and Swarms in these areas are Hidden if their unit made no ranged attacks this turn or last. Enemies can see Hidden models only within 15", or 12" when intervening Dense terrain prevents full visibility.'),
        ('Reserves and Deep Strike','Normal ingress is in Move Units, usually rounds 2-3. Place wholly within 6" of an edge, more than 8" horizontally from enemies, outside enemy deployment before round 3. If all models have Deep Strike, set up anywhere over 8" horizontally from enemies, even in enemy deployment. No further move before the next Charge phase. A clear charge from just over 8" needs 9+.'),
        ('Cover','Check each firer separately. Every target model must qualify. Infantry, Beasts and Swarms qualify inside any terrain area. Any model qualifies if intervening terrain features or obscuring areas prevent full visibility. Cover worsens BS by one. Ignores Cover has no effect against a unit with Stealth.')]:
        f.card(title,body)
    f=Flow(b,'shootingtypes','Moving and shooting','Training','Check coherency at setup and after each move. At turn end remove models one at a time until coherent.')
    f.card('Move between units','Normal moves and Advances start and finish unengaged. Models can cross friendly models. Monsters and Vehicles making either move may cross enemies except enemy Monsters and Vehicles. Rotate freely about the centre. Keep bases on the board and finish without overlap.','Core 03 and 17',URL['1hsti6ax'])
    f.card('Fall Back','Start engaged and finish unengaged. Use Ordered Retreat or choose Desperate Escape to pass through enemies. Battle-shocked units must use Desperate Escape. For that mode roll a hazard per model before moving. Unless already Battle-shocked, test for Battle-shock afterwards.','Core 09.07',CORE+'#page=33')
    f.card('Roll for hazards','Roll all hazard dice together. Each 1 or 2 inflicts one mortal wound on the unit, or three if every model is a Monster or Vehicle. For Hazardous weapons roll once per weapon selected after the unit finishes all its attacks.','Core 06.03 and 24.15',CORE+'#page=24')
    f.card('Choose how to shoot','Select each eligible unit at most once per phase. Normally choose one visible, unengaged target in range per gun. Finish one target before the next. If unengaged after Advancing, fire only Assault weapons. For Indirect shooting see 10.07. Shooting prevents starting actions this phase.','Core 04 and 10',CORE+'#page=34')
    f.card('Shoot into combat','When engaged without Advancing, use Close-quarters weapons against units you engage. Monsters and Vehicles can also fire other guns or shoot out, at -1 to hit. In your Shooting phase anyone can target engaged Monsters or Vehicles at -1 to hit if otherwise eligible. Neither penalty applies to Close-quarters weapons fired into your own combat. Never fire Blast at engaged units.','Core 10.06 and 17.03',CORE+'#page=62')
    f=Flow(b,'meleesteps','Fighting up close','Training','The player taking the turn makes all initial pile-ins first. The opponent then makes theirs.')
    f.card('Pile in up to 3"','Engaged units select all enemies they engage. Unengaged units that charged select one or more enemies within 5". Keep models in base contact still. Move each moving model closer to its closest selected unit, engaging it if possible. Keep each model’s previous engagements. The unit must end engaged.','Core 12.02–03',CORE+'#page=40')
    f.card('Pick the next fighter','Fight once if engaged now, engaged at Fight step start or you made a charge move this turn. The player taking the turn picks first. Alternate Fights First units, skipping a player with none. When neither has one, whoever is due picks an ordinary fighter. Keep alternating and check for newly eligible Fights First units.','Core 12.04',CORE+'#page=40')
    f.card('Declare melee attacks','Fight normally if engaged. If unengaged now or unengaged at Fight step start and engaged later, Overrun allows another pile-in before attacks. For an unengaged pile-in choose enemies within 5". Each model attacks only units it engages. Declare any split before rolling, at least one attack per target. Use the same wound and save steps as shooting.','Core 04 and 12.05–06',CORE+'#page=41')
    f.card('Consolidate up to 3"','After fights, units eligible to fight this phase may consolidate, turn player first. If engaged, follow the pile-in movement restrictions. Otherwise, if enemies are within 3", select one or more of those units. Move models closer to their closest selected unit, engaging it if possible. End engaged with all selected units. Enemies now engaged that have yet to fight must fight immediately.','Core 12.07–08',URL['core'])
    f.card('Move to an objective','Only if unengaged with no enemy within 3", select an objective within 3". Each moving model must finish in range if possible, otherwise closer. End the unit in range and unengaged.','Objective consolidation',CORE+'#page=42')
    f=Flow(b,'deployment','Event deployment','Training','Warhammer Event Companion v1.4, pages 1–2   /   Core Rules 19–20')
    f.card('Build the battlefield','At muster, Leaders may attach to eligible Bodyguards and Support must do so. Record one available disposition for the event. Find the other player’s symbol on your own card. Set up the chosen layout on a 44" × 60" battlefield. Agree on edges, then roll off. The winner chooses Attacker or Defender. Secretly select your secondary mode and any Fixed pair, then reveal together.','Before deployment',EVENT+'#page=2')
    f.card('Declare formations','Secretly record transports and their passengers first, then strategic reserves. Reveal together. Fortifications cannot start in reserve. Cap starting reserves at half your battle-size points limit. Include passengers only if their transport starts in reserve. A unit still in reserves without an ingress by round 3 end is normally destroyed. Repositioned units and passengers in transports that arrived by ingress are exceptions.','Core 20',CORE+'#page=68')
    f.card('Deploy one unit at a time','Defender starts. Alternate placing units wholly in your own deployment zone, except reserves or units with special setup rules. Placing a Titanic unit skips your next placement. When one side finishes, the other places its remaining units.','Event step 8',EVENT+'#page=2')
    f.card('Redeploy and roll off','Alternate permitted redeployments, Attacker first. Units put into reserves at this step do not count towards the starting reserve limit. Roll off again. The winner takes first turn. Alternate pre-battle rules starting with that player. Play five rounds even if an army has no models left.','Event steps 9–13',EVENT+'#page=2')
    f.card('Control for actions','A unit controls an objective when it is in range, it contains a model with at least 1 OC and your army controls it. A secured objective stays yours until an opponent exceeds your control at phase end.','Core 14',CORE+'#page=52')
    for page in json.loads((ROOT/'references/core-11.json').read_text(encoding='utf8'))['pages']:
        if page['group']!='core':continue
        f=Flow(b,'core'+str(len(b.pages)),page['title'],'Core Stratagems','Normally once each per phase and one per unit per phase. No friendly Battle-shocked targets.')
        for item in page['items']:f.card(item['name'],clean(item['text']),item['meta'],item['source'])
    f=Flow(b,'universal','Rules updates','Core Stratagems','Universal Rules Updates v1.1 and Core Rules appendix')
    update=asset('universal_rules')
    f.card('Costs and extra uses','If a rule grants a Stratagem for 0 CP without naming it, reduce its cost by 1 CP instead. To bypass normal limits on repeated use, a permission must name the Stratagem. A Stratagem that creates an identical replacement for a destroyed unit can be used only once per battle.','Universal updates',update)
    f.card('Ranged protection','A Stratagem restricting ranged targeting to attackers within 12" now uses 18" for that restriction. This change applies specifically to Stratagems with this effect.','Universal updates',update)
    f.card('Disembarkation','Permission to charge after leaving a transport that moved normally uses an assault disembark move. Permission to disembark after a transport Advanced uses a shock disembark move. Apply the relevant movement rules.','Universal updates',update)
    f.card('Older timing names','Resolve rules referring to the Reinforcements step during Move Units.','Core 09.02.03',URL['core'])
    f.card('Leading a unit','An attached unit counts as destroyed only when its last starting model is destroyed. A Leader or Support unit that began attached retains its own leading abilities after the Bodyguard dies. Rules conferred by the Bodyguard expire when it dies, after the attacking unit finishes its attacks if applicable.','Core 19',CORE+'#page=67')
def glossary(b):
    f=Flow(b,'glossary','Keywords in play','Reference','Apply the exact conditions on the matched profile. An ability can refer to one model or its unit.')
    for name,s in [
    ('Leader, Bodyguard and Support','An attached formation deploys and moves together. Count combined Starting Strength. Use the highest surviving Bodyguard Toughness while applicable. A unit has the keywords of its surviving models. One Psyker does not make every model a Psyker.'),
    ('Critical, Lethal and Sustained Hits','Lethal Hits lets you choose an automatic wound on a critical hit. Sustained Hits X generates X additional ordinary hits on a critical hit. Roll to wound for the extra hits. A critical hit does not automatically count as a critical wound.'),
    ('Anti, Precision and Devastating Wounds','Anti-X Y+ makes an unmodified wound roll of Y+ critical against X. On a critical wound, Devastating Wounds deals Damage as mortal wounds after normal damage, with no spillover. Precision can reach a visible Character group before bodyguards.'),
    ('Rapid Fire, Torrent, Blast and Melta','Rapid Fire X adds X attacks at half range. Torrent hits automatically. For each five target models Blast adds one attack, or X for Blast X. Blast cannot target engaged units. Melta X adds X Damage within half range.'),
    ('Heavy, Twin-linked and Psychic','Heavy adds 1 to hit in your Shooting phase if unengaged, not set up this turn and no model moved more than 3". Twin-linked allows a Wound re-roll. Psychic weapons can ignore BS, WS or Hit modifiers. A Psychic ability that causes lost wounds inflicts them by a Psychic attack.'),
    ('Auras, charges and re-rolls','Check distance to the source and all required keywords. Identical auras do not stack. Re-roll a charge as a pair. A re-rolled die cannot be re-rolled again. Check the complete rule before using a reaction.')]:f.card(name,s,'Core reference',CORE+'#page=78')
def events(b,r,choices):
    info=json.loads((ROOT/'references/event.json').read_text(encoding='utf8'))
    orders=info['orders']
    p=b.add('missions','Find your primary','Missions','Chapter Approved 2026-27   /   Tap a mission for scoring or a page range for Event Companion maps.')
    p.bar(115,'Force Disposition',r.get('disposition','Open choice'))
    p.para(39,148,533,'Read the tag above each mission. Take and Hold against Purge the Foe gives you Immovable Object. Your opponent plays Unstoppable Force. Numbers at right refer to the official layout PDF.' if r.get('general') else 'Options from the detachment index • '+(', '.join(choices) or 'Check your pack')+'. Choose one per pickup game or one for the event. Read your side of the pairing, then find its mission in the following pages.',11.6)
    x=[46,274,497]
    for j,(a,bb,l,rgt) in enumerate(info['raw']):
        y=203+j*31
        p.box(38,y,536,30,WHITE if j%2 else WHITE2)
        for px,title,tag in zip(x,[l,rgt],[orders[a],orders[bb]]):
            p.text(px,y+11,tag.upper(),'Cap',9.5,b.accent if tag in choices else MUTED,0,210)
            p.text(px,y+25,title,'Strong',11.15,b.ink,0,213)
            p.jump(px-5,y,217,30,'primary'+str(orders.index(tag)))
        p.text(565,y+20,str(9+3*j)+'-'+str(11+3*j),'Cap',12,b.accent,1,60)
        p.jump(493,y,80,30,EVENT+'#page='+str(9+3*j))
    p.para(38,680,535,'Tap a mission for scoring or a page range for its three layouts. Cap primary and secondary separately at 15 VP per round and 45 per game. End-of-battle awards bypass the round cap only. Battle Ready adds 10 VP.',11.5)
    for i,order in enumerate(orders):
        f=Flow(b,'primary'+str(i),order,'Missions','Check at your Command phase end in rounds 2-4 and at your turn end in round 5 unless stated.')
        f.text('Turn end means your turn end unless stated. “Away from home” excludes your home objective. “More” compares your count with the opponent’s. End-of-battle awards bypass the round cap. They still count towards 45 VP.',11.45)
        for j,body in enumerate(info['steps_primary'][i]):
            a,bb,v,w=next(x for x in info['raw'] if x[:2]==[min(i,j),max(i,j)])
            f.card(v if i<=j else w,body,'vs  '+orders[j],'primary'+str(j),11.45)
    f=Flow(b,'actions','Actions and markers','Missions','Apply mission exceptions and check the operator at completion.')
    for i,(name,rule) in enumerate(info['actions']):
        if i<2:f.card(name,rule,'Core 16, 10 and 01',CORE+'#page=58')
        else:f.card(name,rule,'Event Companion',EVENT+'#page=4')
    f=Flow(b,'secondary','Fixed or Tactical','Missions','Each side chooses a mode independently. Only active missions can score.')
    f.text('Fixed • Select two of these four. Keep both all game, ignore draw instructions and cap each at 20 VP. Tactical • Shuffle all 18. Draw two new cards at your Command start. Keep unscored cards unless discarded. Discard a card when you score it. Apply the overall secondary limits.',11.75)
    for name,timing,fixed,tac,tip in info['dual']:
        f.card(name,'Fixed   /   '+fixed+'\nTactical   /   '+tac+'\n'+tip,timing,sz=11.3)
    for k in (0,6):
        f=Flow(b,'tactical'+str(k),'Tactical targets' if not k else 'Territory and defence','Missions','Tactical only   /   Apply the card at its own timing window.')
        for name,val,timing,rule,tip in info['tactical'][k:k+6]:
            f.card(name,timing+'. '+rule+' '+tip,val,sz=11.0)
    f=Flow(b,'tasks','Cleanse and Plunder','Missions','Two Tactical actions. Check eligibility before giving up a unit’s shooting.')
    f.card('Cleanse','Start in your Shooting phase with an eligible unit in range of an objective other than home. Choose one unit per objective. At your turn end the acting unit must control it. Score 2 VP for one objective cleansed this turn or 5 VP for two or more.','2 or 5 VP')
    f.card('Plunder','Pick a unit in an eligible terrain area outside your territory in your Shooting phase. Start once per turn. Complete immediately. At your turn end score 5 VP if you plundered an area this turn.','5 VP')
    f.card('Drawing the other action','When you draw either card while the other is already active, you may draw a replacement and shuffle the newly drawn action back into the deck. If you keep both, assign different units to them.')
    f.card('A marker on the flank','Your unit begins Cleanse on a neutral objective. By the end of your turn its models in range contribute 4 OC and the enemy contributes 3. With control established before the end effects, the unit completes the action. This is your first Cleanse, worth 2 VP.','Worked example')
    f.card('Keep the score','Use the ledger for both players. Enter your primary, your secondary points and CP remaining. Track individual Fixed limits separately. Add Battle Ready once. The form stores your entries and leaves the arithmetic to you.','Open ledger','score')

def logs(b,r,calc):
    rows=r['units']
    for n in range(0,len(rows),9):
        p=b.add('watch' if not n else 'watch'+str(n),'Unit register','Logbook','Tap a name for the profile. Mark reserves, once-per-battle uses and remaining strength.')
        p.bar(116,'Names and assignments','R   /   Reserve      U   /   Used')
        for i,u in enumerate(rows[n:n+9]):
            y=148+i*62;k='u'+str(i+n+1)
            p.box(38,y,536,60,WHITE if i%2 else WHITE2)
            p.text(48,y+18,str(n+i+1).zfill(2)+'   '+u['name'],'Strong',12,b.accent,0,218)
            p.jump(41,y,227,26,k)
            p.text(48,y+37,str(u['models'])+' models   /   '+str(calc['prices'][u['id']])+' pts','Body',11)
            p.text(48,y+51,'Joined to '+u['joins'] if u.get('joins') else 'Warlord' if u['id']==r['warlord'] else 'Allied' if u.get('allied') else 'Roster entry '+u['id'],'Body',10.25,MUTED,0,206)
            p.small(274,y+18,'Left / W',56);p.field(274,y+24,50,23,k+'_left',u['name']+' remaining',10,6)
            p.small(335,y+18,'R',12);p.small(358,y+18,'U',12)
            for ix,flag in enumerate(['Reserve','Used']):p.field(334+23*ix,y+28,14,14,k+'_'+flag,u['name']+' • '+flag,check=True)
            p.small(387,y+18,'Leader, effect or target',180)
            p.field(387,y+24,176,23,k+'_memo',u['name']+' notes',10,32)
        p.text(38,728,'Use a separate copy for each game. Unit numbers follow roster order.','Italic',13,b.accent)
    p=b.add('orderslog','Round orders','Logbook','Enter a unit or objective. Check the box when resolved. Uncheck it to reuse the sheet.')
    for i in range(5):
        y=115+i*121;p.bar(y,'Round '+str(i+1),'Command    /    movement    /    reactions')
        for j,t in enumerate(['Command ability or target','Movement and action','Reaction or once-only use']):
            x=39+j*180;p.small(x,y+46,t,166)
            p.field(x,y+54,171,26,'order%d_%d'%(i,j),t+' round '+str(i+1),10,32)
            p.field(x,y+89,13,13,'order_used%d_%d'%(i,j),'Resolved '+t+' round '+str(i+1),check=True)
            p.text(x+20,y+100,'Resolved','Body',10.8)
    for num,item in enumerate(r.get('trackers',[])):
        cols=item['columns'];assert 1<=len(cols)<=6
        p=b.add('specific'+str(num),item['title'],'Logbook','One line per battle round. Enter results by hand or type directly into the boxes.')
        if p.para(38,120,532,item.get('instructions',''),12)>224:raise ValueError('Shorten tracker instructions.')
        w=478/len(cols)
        for j,name in enumerate(cols):p.small(88+j*w,245,name,w-8)
        for i in range(5):
            y=255+i*90;p.box(38,y,536,84,WHITE if i%2 else WHITE2)
            p.text(55,y+50,str(i+1),'Title',17,b.accent)
            for j,name in enumerate(cols):p.field(88+j*w,y+17,w-6,47,'custom%d_%d_%d'%(num,i,j),name+' round '+str(i+1),10,int((w-6)/6)*2,True)
    p=b.add('score','Battle ledger','Logbook','Event play   /   Record both sides, apply the caps and add each total manually.')
    for j,title in enumerate(['Your force','Opposing force']):
        x=38+275*j
        p.small(x,127,title+'    /    primary mission',257)
        p.field(x,135,259,26,'primary'+str(j),title+' primary',11,40)
        p.small(x,183,'Secondary mode and cards',254)
        p.field(x,190,259,37,'secondaries'+str(j),title+' secondaries',10,78,True)
    p.bar(245,'Round scores','Primary   /   secondary    /    CP left')
    for q,labels in enumerate([['Round'],['Your P','Your S','CP','Their P','Their S','CP']]):
        for j,label in enumerate(labels):p.small(46+q*68+j*77,290,label,70)
    for i in range(5):
        y=301+46*i;p.box(38,y,536,43,WHITE2 if i%2==0 else WHITE)
        p.text(64,y+28,str(i+1),'Title',14,b.accent)
        for j,lab in enumerate(['primary','secondary','CP','enemy primary','enemy secondary','enemy CP']):
            p.field(111+77*j,y+8,66,26,'round%d_%d'%(i,j),lab+' round '+str(i+1),11,4)
    p.small(42,550,'End of battle',99)
    for j,lab in enumerate(['primary','secondary','enemy primary','enemy secondary']):
        p.field(149+106*j,531,94,23,'battle_end'+str(j),lab+' end-of-battle bonus',11,4)
        p.small(150+106*j,568,['Your P','Your S','Their P','Their S'][j],94)
    for j,t in enumerate(['Your final score','Their final score']):
        x=38+274*j;p.small(x,590,t,252)
        for idx,lab in enumerate(['P / 45','S / 45','Ready / 10','VP / 100']):
            p.text(x+65*idx,607,lab,'Strong',10.2)
            p.field(x+65*idx,612,59,24,'sum%d_%d'%(j,idx),t+' '+lab,11,4)
    p.para(38,643,535,'Cap each category at 15 per round. Add battle-end points separately, then cap at 45 each. Each Fixed card caps at 20. Battle Ready adds 10. CP is separate.',11.4)
    p.small(38,686,'Result and tiebreak if your mission uses one',536)
    p.field(38,695,536,31,'outcome','Result',11,80)
    p=b.add('report','After the battle','Logbook','Keep this page with your army. Use the last entry as the opening of your next chapter.')
    for j,lab in enumerate(['Date, opponent and battlefield','The moment the lead changed','Which unit earned its place?','An interaction to check before the next game','The last scene and the next order']):
        y=110+j*122;p.bar(y,lab,str(j+1).zfill(2))
        p.field(38,y+30,536,76,'report_'+str(j),lab,11,315,True)

def mapboard(b,r):
    spec=r.get('map',{})
    bw,bh=spec.get('size',[60,44])
    if not (0<bw<=500 and 0<bh<=500):raise ValueError('Board size is measured in inches')
    p=b.add('map',spec.get('title','Deployment planner'),'Briefing',spec.get('caption','Blank planning grid   /   Copy the chosen map from the mission pack before setting up.'))
    p.bar(110,'Battlefield   /   %g" × %g"'%(bw,bh),'Origin   /   lower left')
    scale=min(504/bw,365/bh);dx=scale*bw;dy=scale*bh
    left,top=306-dx/2,154+(365-dy)/2
    def pt(x,y):
        if not (0<=x<=bw and 0<=y<=bh):raise ValueError('Map item outside the battlefield')
        return (left+x*scale,top+dy-y*scale)
    p.box(left,top,dx,dy,WHITE)
    for z in spec.get('zones',[]):
        coords=[pt(a,b) for a,b in z['points']]
        p.items.append(('polygon',coords,z['color']))
    step=spec.get('step',max(1,math.ceil(max(bw,bh)/16)))
    if not isinstance(step,int) or step<1:raise ValueError('Positive integer grid step required')
    for n in range(0,int(bw)+1,step):
        x,y=pt(n,0);p.line(x,y,x,top,LINE,.4);p.text(x,y+13,n,'Cond',9,MUTED,.5)
    for n in range(0,int(bh)+1,step):
        x,y=pt(0,n);p.line(x,y,left+dx,y,LINE,.4);p.text(x-6,y+3,n,'Cond',9,MUTED,1)
    p.box(left,top,dx,dy,None,b.ink,1)
    for obj in spec.get('terrain',[]):
        x,y,w,h=obj['box'];a,v=pt(x,y+h);pt(x+w,y)
        p.box(a,v,w*scale,h*scale,obj.get('color','#DDD6C6'),MUTED)
        if obj.get('label'):p.text(a+w*scale/2,v+h*scale/2+3,obj['label'],'Cap',10,b.ink,.5,w*scale-2)
    for obj in spec.get('objectives',[]):
        a,v=pt(*obj['at']);p.items.append(('circle',a,v,9,b.ink))
        p.text(a,v+3,obj['label'],'Cap',10,HONEY,.5,15)
    caption=spec.get('legend','Use the grid for plans only. Mark the deployment zones, terrain, objective centres and arrival routes. The official map controls placement. Tap the header for the Event Companion.')
    if p.para(38,546,536,caption,11.7)>601:raise ValueError('Shorten the map key.')
    pair=next((m for m in r.get('matches',[]) if m['opponent']==r.get('opponent')),None)
    p.jump(38,110,536,25,spec.get('source',EVENT+('#page='+str(pair['page']) if pair else '')))
    for i,t in enumerate(('Mission and deployment','Route for the largest base','First objective and backup','Reserved units and entry')):
        x=38+274*(i%2);y=620+(i//2)*59;p.small(x,y,t,258)
        p.field(x,y+5,261,36,'setup'+str(i),t,10,86,True)
    if spec.get('source'):r.setdefault('sources',[]).append({'name':'Deployment map','text':spec.get('caption',spec.get('title','Deployment planner')),'source':spec['source']})

def exercises(b,r):
    f=Flow(b,'practice','Roll a volley','Training','A dice exercise using example values. Apply the actual weapon row in a game.')
    f.card('Choose the target','Start with six shots at BS 3+, Strength 5, AP -1 and Damage 2. The target has Toughness 4, a 3+ armour save and one wound per model. Assume plain attacks, no cover, modifiers, re-rolls or special abilities.','Training profile')
    f.table(['Step','Dice','Result'],[['Hit on 3+','1, 2, 3, 4, 5, 6','Four hits. The 6 is critical and scores one hit here.'],['Wound on 3+','2, 3, 4, 6','Three successful wounds. Strength exceeds Toughness.'],['Save on 4+','2, 4, 5','Only the 2 fails. The 4 and 5 pass after applying AP.'],['Damage','2 per failed save','One model is destroyed. Its spare point of damage is lost.']],[114,116,306],11.65)
    f.card('Change just one thing','If the same target has an applicable 4+ invulnerable save, AP does not change it. Use the same die to check both saves. You only need to pass one. If an attack ignores armour entirely, check whether the invulnerable save is still allowed.','Saving throws',CORE+'#page=19')
    if r.get('general'):
        f.card('Use your own models','Read one weapon from your datasheet. Count the bearers and use their actual attacks. Record each result below.','Open attack sequence','fire')
    else:f.card('Try a weapon from the roster','Open the first unit file. Pick one equipped weapon, count the number of bearers and declare a legal target. Check the range, the chosen profile and every ability before picking up dice.','Open unit files','u1')
    f.room(82);p=f.p
    for j,t in enumerate(('Shots','Hits','Wounds','Failed saves','Models lost')):
        x=38+j*108;p.small(x,p.y+12,t,97);p.field(x,p.y+18,100,28,'practice'+str(j),t,12,7)
    f=Flow(b,'checklist','Turn checklist','Logbook','Check control at each phase end and turn end. Clear boxes between turns.')
    for i,(heading,lines) in enumerate([
        ('Command',['Resolve start effects and Tactical draws. Update CP.','Check Battle-shock, Command abilities and scoring.']),
        ('Movement',['Check reserves, transport declarations and coherency.','Measure from the correct base or hull. Check the path.']),
        ('Shooting',['Complete start effects. Declare actions and attacks.','Resolve saves, damage, Hazardous and enemy reactions.']),
        ('Charge',['Declare a charge, roll, then select eligible targets.','Finish each move legally and check coherency.']),
        ('Fight and turn end',['Resolve pile-ins, fight priority and final movement.','Check control, finish actions, score and record spent abilities.'])]):
        y=111+i*116;p=f.p;p.bar(y,heading,'Window '+str(i+1))
        for j,txt in enumerate(lines):
            yy=y+37+j*32;p.field(46,yy,16,16,'turn%d_%d'%(i,j),txt,check=True);p.text(75,yy+12,txt,'Body',12.4,b.ink,0,486)
    p.text(38,721,'Open the round sequence for the full timing notes.','Strong',12,b.accent)
    p.jump(38,699,533,31,'turn')
