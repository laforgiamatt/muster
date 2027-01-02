"""Short, original in-character asides. No roster data leaves the renderer."""
from random import SystemRandom

LINES = {
 1446:("I have assigned the inner gate to {unit}. Let the captains argue over the honour of the outer wall.", "I counted the steps from {unit} to the throneward door. A single stride too many. I shall stand there myself."),
 2518:("I asked {unit} to leave their champion to me. I did not specify which champion.", "I shall listen for the moment the enemy turns to face {unit}. That is when I draw the second blade."),
 374:("In the Librarium I saw a thousand endings for {unit}. I have come to forbid them all.", "I have given {unit} the first syllable of its true name. I pray I never have to speak the rest."),
 380:("The blade offered me the lives of {unit} in exchange for a word. I have been silent since dawn.", "I keep {unit} where I can see them. It is easier to refuse the blade when I can see what it would cost."),
 924:("I have given {unit} the honour of the first breach. Let the corpse-god count what it costs him.", "They sent me a map of the walls. I sent it back with one mark upon it, the place where {unit} will enter."),
 929:("I promised {unit} a share of the spoils. I intend to leave them a city worth fighting over.", "I shall carve the name of {unit} into the gates. The defenders may read it as they run."),
 936:("When I raise the book, even the guns of the faithful fall silent. I want to hear {unit} answer me.", "I have written a new verse for {unit}. The last line requires a sacrifice."),
 939:("I have bound the shadow of {unit} to the wrong side of the wall. The sentries are already firing at it.", "I shall draw a door in the smoke for {unit}. Pray that nothing comes through first."),
 928:("I have asked {unit} to bring me one prisoner intact. My assistants have begun taking wagers.", "I could improve upon {unit}. A pity we have so little time before the trial."),
 1031:("I remember the light of Prospero. For one breath, I shall let {unit} see it as I did.", "I have seen {unit} cross this ground before, on a world that has yet to be born."),
 1032:("I found the name of {unit} in a book I burned nine centuries ago. This time I shall read to the end.", "I have moved {unit} a single pace from the place foretold. Already the stars disagree."),
 1472:("I cast the bones for {unit}. One still hangs in the air.", "I can see the tracks of {unit} in tomorrow’s ash. I must follow before the wind rises."),
 1036:("I traded a century of memory for the hour in which {unit} must strike. I wonder whose face I lost.", "I wear the face that {unit} remembers. It will serve until the last seal breaks."),
 'QT':("I hear my ancestors through the throne. They are wagering on whether {unit} will reach the walls before I do.", "I have marked the horizon for {unit}. Everything closer belongs to my guns.", "The throne howls for a hunt. I give {unit} a head start and loose the hounds.")
}
LINES['DRU']=("I promised them a fair contest. I neglected to mention {unit}.","The first gate is mine. I leave the governor and his brave little guard to {unit}.","I have a buyer for the entire garrison. Tell {unit} to leave the officers alive.")
SOLO={
 'DRU':("I paid for the names of every sentry. The last one was my own.", "The governor asked what a sunrise costs. Tonight I collect."),
 'AC':("I have no need of a relief watch. I gave my oath before this city had a name.", "I have stood at this door for nine nights. Tonight something knocked from within."),
 'GK':("I have sealed the last ward from the wrong side. May my brothers forgive the choice.", "I shall speak its name only once. The silence afterwards will tell me if I was right."),
 'CSM':("I remember this fortress when it flew our colours. I have come for the banner.", "They asked for my terms. I told them to open the gates and count the skulls on my armour."),
 'TS':("I close my eye and count the futures in which the library survives. There is still one.", "I found my own handwriting on the seal. I have no memory of placing it there."),
 'QT':("I can still hear the pilot who sat here before me. He begs me to turn back.", "I let the defenders finish their hymn. My war horn knows the final note.")
}

# Each observation is narrated, without putting speech in a silent character's mouth.
SCENES={
 'AC':('At the approach of {unit}, the sentries knelt. One remained standing. He had been given no order to leave his post.',
       'A scribe began to record the names of {unit}. By the time the column passed, he had finished the first.',
       'The oldest seal on the door bore the name of {speaker}. The wax was still warm.',
       'The palace guns fell silent for six heartbeats. In that interval {unit} crossed the killing ground.'),
 'GK':('In the wake of {unit}, every mirror in the hospice showed an empty room.',
       'The ward beneath the flagstones broke at the touch of {speaker}. Something below breathed out.',
       'The ship’s rolls listed {unit} among the dead. The ink had been dry for three centuries.',
       'A child had drawn the heraldry of {unit} on the cellar wall. No mortal had seen it before.'),
 'CSM':('The herald read the terms of surrender. Halfway through the first sentence, {unit} came through the wall.',
        'An officer recognised the old campaign badge of {unit}. He tore its twin from his coat.',
        'The last signal from the bastion was a request for the correct form of address for {speaker}.',
        'The defenders had struck the name of {speaker} from the monument. The stone remembered.'),
 'TS':('A gust of red dust traced the route of {unit} across the map. The dust moved against the wind.',
       'Every clock in the observatory stopped as {unit} passed. One began to count backwards.',
       'The ninth reflection of {speaker} stayed behind to finish the spell.',
       'A scholar had translated the inscription as a warning. At the approach of {unit}, it became an invitation.'),
 'QT':('The surveyor drew a lake where {unit} had stood. By morning the footprint had filled with rain.',
       'A brass tooth fell from the chapel bell as {unit} drew near. The bell had never had teeth.',
       'The auspex counted one more engine than the scouts could see. It walked in the shadow of {speaker}.',
       'A hundred voices answered the challenge of {speaker}. All came from inside the cockpit.'),
 'DRU':('The arena seats sold out an hour before {unit} made the first cut.',
        'The escape route had been left unguarded. At its end, {unit} waited in perfect darkness.',
        'A glass vial changed hands in the gallery. Inside it hung the first scream won by {speaker}.',
        'The last survivor gave a perfect description of {unit}. The next morning he paid to forget it.')}
EXTRA={
 'AC':('I have seen {unit} hold a narrower gate against worse odds. I remember the names of those who paid for it.',
       'Let {unit} see the seal upon this order. They will know why I broke it.',
       'I will take the lower stair. Tell {unit} that nothing is to ascend it, even in my likeness.'),
 'GK':('I heard {unit} answer the challenge twice. The second voice came from beneath the ice.',
       'I have struck one word from the litany of {unit}. It was listening.',
       'When {unit} return, I shall ask each for a memory we never shared. Pray none can give it.'),
 'CSM':('I still have the keys to this fortress. Tell {unit} to bring me the doors.',
        'I have promised the first gun to {unit}. The gunners are mine.',
        'I carved the oath of {unit} into my armour. Tonight I shall see how deep it goes.'),
 'TS':('I sealed the hour of our defeat in glass. Tell {unit} to tread carefully.',
       'I dreamt of {unit} in a city of blue fire. This morning I found ash in my gauntlet.',
       'I have spent nine lives seeking the road that brings {unit} home. This is the tenth.'),
 'QT':('I remember when this valley was a city. Tell {unit} to keep pace.',
       'The throne knows the tread of {unit}. So did my father, before it swallowed him.',
       'I have silenced the warning runes. I want to hear {unit} break their line.'),
 'DRU':('I have sold the applause twice. Now {unit} must earn it.',
        'I let one sentry escape. How else would {unit} find the rest?',
        'My rivals paid to see {unit} die. I do adore a disappointed audience.')}
PERSONAL={
 1446:'I set {unit} a test of vigilance. Only they thought to challenge me.',
 374:'I have hidden the last page of the prophecy from {unit}. It was written in my hand.',
 380:'The sword knows what {unit} fear. Tonight it must make do with me.',
 924:'I marched beneath the Emperor’s eagles once. Tell {unit} to leave one standing for me.',
 928:'I have a sample from {unit} older than this empire. Let us see what time has improved.',
 1031:'Once I would have moved a mountain for {unit}. Today I need move only a single thought.',
 1032:'I asked the dust for the names of {unit}. For a moment I heard my brothers laugh.',
 373:'I have walked this road in the warp. This time I see the footprints of {unit} beside mine.',
 640:'I gave {unit} the whole arena. For myself I need only the width of a blade.',
 1660:'I have sighted along the barrels of my destructor. Tell {unit} to clear the ridge.'}
for sheet,line in PERSONAL.items():
    LINES[sheet]=LINES.get(sheet,())+(line,)


LINES.update(AE=('I have seen the dawn without {unit}. It is a cruel light.',),SM=('Leave the breach to {unit}. I will hold the stair.',),QI=('My ancestors call for glory. I would sooner bring {unit} home.',))
SOLO.update(AE=('One path remains. I would have chosen any other.',),SM=('My brothers counted the cost. I shall pay it.',),QI=('The throne remembers this ground. So do I.',))
EXTRA.update(AE=('Tell {unit} to wait for the second shadow.',),SM=('I have sworn the names of {unit} will be remembered.',),QI=('Sound the horn twice. Let {unit} know I still live.',))
SCENES.update(AE=('In the reflection of the blade, {unit} had already crossed the bridge.', 'The last rune fell. Only {unit} remained in the prophecy.'),SM=('The sentry died at his post. At dawn {unit} relieved him.', 'The guns fell silent as {unit} advanced through the ash.'),QI=('When {unit} passed the chapel the bells rang of their own accord.', 'The herald read the names of the dead until the arrival of {unit} drowned his voice.'))

def write_voices(r):
    rng=SystemRandom()
    units=r['units']
    lord=next(u for u in units if u['id']==r['warlord'])
    used=set()
    def say(speaker,target,narrate=False):
        sheet=int(speaker['sheet_id'])
        narrate=narrate or sheet in (2088,643,4160)
        fid=speaker.get('faction_id',r['faction_id'])
        fallback=SOLO.get(fid,("I will hold this ground until the last of us has crossed.",))
        if narrate:
            lines=SCENES[fid]
        elif target:
            lines=LINES.get(sheet,LINES.get(fid,()))+EXTRA[fid]
        else:
            lines=fallback
        # Prefer unused lines for each speaker, then vary the addressed formation.
        options=[s for s in lines if (speaker['id'],s) not in used] or lines
        line=rng.choice(options)
        used.add((speaker['id'],line))
        name=(target or speaker)['name']
        if narrate:return line.format(unit=name,speaker=speaker['name'])
        return '“'+line.format(unit=name)+'”   —   '+speaker['name']
    def companion(speaker):
        others=[v for v in units if v['id']!=speaker['id']]
        bonds=[v for v in others if v['id']==speaker.get('joins') or v.get('joins')==speaker['id']]
        return rng.choice(bonds or others) if others else None
    r['story']=[dict(title='Words before battle',text=say(lord,companion(lord)),art=lord.get('art'),
                     after=r['disposition']+'   /   '+', '.join(d['name'] for d in r['detachments']))]
    # Give each manual a narrated opening, then alternate styles across the files.
    lead=companion(lord)
    r['story'][0]['text']=say(lord,lead,True)+'\n\n'+r['story'][0]['text']
    offset=rng.randrange(3)
    for n,u in enumerate(units):
        if u.get('character'):
            u['voice']=say(u,companion(u),(offset+n)%3==0)
        else:
            speaker=next((v for v in units if v.get('joins')==u['id']),lord)
            u['voice']=say(speaker,u,(offset+n)%3==0)
