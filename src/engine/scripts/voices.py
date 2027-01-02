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

def write_voices(r):
    rng=SystemRandom()
    units=r['units']
    lord=next(u for u in units if u['id']==r['warlord'])
    used=set()
    def say(speaker,target):
        fid=speaker.get('faction_id',r['faction_id'])
        fallback=SOLO.get(fid,("I will hold this ground until the last of us has crossed.",))
        lines=LINES.get(int(speaker["sheet_id"]),LINES.get(fid,fallback)) if target else fallback
        # Prefer unused lines for each speaker, then vary the addressed formation.
        options=[s for s in lines if (speaker['id'],s) not in used] or lines
        line=rng.choice(options)
        used.add((speaker['id'],line))
        name=target['name'] if target else ''
        return '“'+line.format(unit=name)+'”   —   '+speaker['name']
    def companion(speaker):
        others=[v for v in units if v['id']!=speaker['id']]
        bonds=[v for v in others if v['id']==speaker.get('joins') or v.get('joins')==speaker['id']]
        return rng.choice(bonds or others) if others else None
    r['story']=[dict(title='Words before battle',text=say(lord,companion(lord)),art=lord.get('art'),
                     after=r['disposition']+'   /   '+', '.join(d['name'] for d in r['detachments']))]
    if r['faction_id']=='DRU':r['story'][0]['text']="The governor had paid for one more dawn. A blade cut the last cable of the orbital mirror. Sunlight swept across the prison yards. Only then did the raiders open the gates.\n\n"+r['story'][0]['text']
    for u in units:
        if u.get('character'):
            u['voice']=say(u,companion(u))
        else:
            speaker=next((v for v in units if v.get('joins')==u['id']),lord)
            u['voice']=say(speaker,u)
