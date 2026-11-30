# Released under the MIT License. PORT BY ONYX$OUL-1
"""Local only. Declarative party configuration; no executable user plugins or account items."""
import json
import re
import importlib
import onyxstudio
from pathlib import Path
import bascenev1 as bs
from bascenev1lib.actor.scoreboard import Scoreboard

GAMES = {
    'Death Match': ('deathmatch', 'DeathMatchGame'), 'Elimination': ('elimination', 'EliminationGame'),
    'Keep Away': ('keepaway', 'KeepAwayGame'), 'King of the Hill': ('kingofthehill', 'KingOfTheHillGame'),
    'Chosen One': ('chosenone', 'ChosenOneGame'), 'Hockey': ('hockey', 'HockeyGame'),
    'Football': ('football', 'FootballTeamGame'), 'Conquest': ('conquest', 'ConquestGame'),
    'Assault': ('assault', 'AssaultGame'), 'Capture the Flag': ('capturetheflag', 'CaptureTheFlagGame')}
STOCK_MAPS = frozenset(('Hockey Stadium','Football Stadium','Bridgit','Big G','Roundabout','Monkey Face','Zigzag','The Pad','Doom Shroom','Tip Top','Crag Castle','Happy Thoughts','Step Right Up','Courtyard','Rampage'))
SKINS = {}; RULES = {}; ROSTER = []; INITIALIZED = False; LIMIT = 1; ROUNDS = []; SHUFFLE = False

def named(s):
    return isinstance(s, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]{0,23}', s) is not None

def rgb(s):
    if not isinstance(s, str) or not re.fullmatch('#[a-fA-F0-9]{6}', s): raise ValueError('invalid color')
    return tuple(int(s[i:i+2], 16) / 255.0 for i in (1, 3, 5))

def number(v, low, high):
    if type(v) is not int or not low <= v <= high: raise ValueError('invalid party number')
    return v

class BeaconPlayer(bs.Player['BeaconTeam']): pass
class BeaconTeam(bs.Team[BeaconPlayer]):
    def __init__(self): self.points = 0

class BeaconDash(bs.TeamGameActivity[BeaconPlayer, BeaconTeam]):
    """An original local race to moving checkpoint rings, not the store Race game."""
    name = 'Beacon Dash'
    description = 'Run through the glowing checkpoint before the other players.'
    scoreconfig = bs.ScoreConfig(label='Beacons')
    available_settings = [bs.IntSetting('Beacons', min_value=1, default=5), bs.IntSetting('Time Limit', min_value=15, default=60), bs.BoolSetting('Epic Mode', default=False)]
    @classmethod
    def get_supported_maps(cls, sessiontype): return bs.app.classic.getmaps('melee')
    def __init__(self, settings):
        super().__init__(settings); self._board=Scoreboard(); self._goal=number(settings['Beacons'],1,15)
        self._secs=number(settings['Time Limit'],15,300); self.slow_motion=bool(settings['Epic Mode']); self.default_music=bs.MusicType.SPORTS
        self._spots=[]; self._spot=0; self._last_hit=0.0; self._closed=False; self._mark=None; self._lamp=None
    def get_instance_description(self): return f'Touch {self._goal} glowing checkpoints to win.'
    def get_instance_description_short(self): return 'reach the glowing ring'
    def on_begin(self):
        super().on_begin(); self.setup_standard_time_limit(self._secs); self.setup_standard_powerup_drops()
        # Authored, on-platform points only. Prefer separated points and avoid flying powerup drops.
        # Start on the authored player/flag platforms, not a central flag pedestal that
        # may sit behind a vertical wall (The Pad) or across a gap on melee maps.
        for p in [*self.map.flag_points, *self.map.ffa_spawn_points, *self.map.spawn_points]:
            xyz=tuple(p[:3]);
            if all((q[0]-p[0])**2+(q[2]-p[2])**2>3 for q in self._spots): self._spots.append(xyz)
        if len(self._spots)<2: self._spots.append(tuple(self.map.get_flag_position(None)))
        self._mark=bs.newnode('locator',attrs={'shape':'circleOutline','size':(2.8,2.8,2.8),'color':(.25,1,.65),'opacity':.94,'draw_beauty':True,'additive':True})
        self._lamp=bs.newnode('light',attrs={'color':(.3,1,.55),'intensity':.68,'radius':.65})
        self._move(); self._board_update(); self._timer=bs.Timer(.12,bs.WeakCall(self._tick),repeat=True)
    def _move(self):
        p=self._spots[self._spot]; self._mark.position=p;self._lamp.position=(p[0],p[1]+.42,p[2])
    def _board_update(self):
        for t in self.teams: self._board.set_team_value(t,t.points,self._goal)
    def _tick(self):
        if self._closed or bs.time()-self._last_hit<.65: return
        x,y,z=self._spots[self._spot]; nearest=None; least=1.8**2
        for player in self.players:
            if not player.is_alive(): continue
            px,py,pz=player.position; d=(px-x)**2+(pz-z)**2
            if abs(py-y)<3.3 and d<least: least=d; nearest=player
        if nearest is None: return
        nearest.team.points+=1; self._last_hit=bs.time(); self._board_update(); self.stats.player_scored(nearest,10,screenmessage=False)
        if nearest.team.points>=self._goal: self.end_game(); return
        self._spot=(self._spot+1)%len(self._spots);self._move()
    def handlemessage(self,msg):
        if isinstance(msg,bs.PlayerDiedMessage):
            super().handlemessage(msg);self.respawn_player(msg.getplayer(BeaconPlayer));return None
        return super().handlemessage(msg)
    def end_game(self):
        if self._closed:return
        self._closed=True; result=bs.GameResults()
        for team in self.teams: result.set_team_score(team,team.points)
        self.end(results=result)

def add_map(row):
    if "tiles" in row:
        onyxstudio.workshop_map(row);return
    c=bs.app.classic; name='Remix / '+row['name']; base=row['base']; tint=rgb(row['tint']); layout=row['layout']; crates=number(row['crates'],0,4)
    if base not in STOCK_MAPS or base in c.store.get_unowned_maps() or name in c.maps or layout not in ('standard','reverse','tight'): raise ValueError('invalid arena remix')
    parent=c.maps[base]
    class Remix(parent):
        def __init__(self):
            super().__init__(); g=bs.getactivity().globalsnode; g.tint=tuple(.55+.80*v for v in tint);g.ambient_color=tuple(.72+.48*v for v in tint)
            if layout=='reverse':
                self.spawn_points=list(reversed(self.spawn_points));self.flag_points=list(reversed(self.flag_points));self.ffa_spawn_points=list(reversed(self.ffa_spawn_points))
            elif layout=='tight':
                self.ffa_spawn_points=[tuple(p[:3])+tuple(v*.24 for v in p[3:6]) for p in self.ffa_spawn_points]
            self.party_crates=[]
            if crates:
                from bascenev1lib.actor.powerupbox import PowerupBoxFactory
                from bascenev1lib.gameutils import SharedObjects
                fac=PowerupBoxFactory.get();mat=SharedObjects.get().object_material
                points=self.powerup_spawn_points or self.ffa_spawn_points
                for pt in points[:crates]:
                    self.party_crates.append(bs.newnode('prop',attrs={'body':'box','position':tuple(pt[:3]),'mesh':fac.mesh,'mesh_scale':1.25,'body_scale':1.25,'color_texture':fac.tex_shield,'reflection':'soft','reflection_scale':[.35],'materials':(mat,)}))
    Remix.name=name; bs.register_map(Remix)

def decorate(actor, char):
    row=SKINS.get(char)
    if not row or row['motif']=='plain': return
    # Ownership by the native actor node ties the ornament's lifetime to this spawn.
    node=actor.node; color=rgb(row['accent']); ring=bs.newnode('locator',owner=node,attrs={'shape':'circleOutline' if row['motif']!='pulse' else 'circle','size':(.93,.93,.93),'color':color,'opacity':.65,'draw_beauty':False,'additive':True})
    node.connectattr('position',ring,'position')
    if row['motif'] in ('pulse','halo'):
        light=bs.newnode('light',owner=node,attrs={'color':color,'radius':.39,'intensity':.36});node.connectattr('torso_position',light,'position')
        if row['motif']=='pulse': bs.animate(light,'intensity',{0:.12,.65:.72,1.3:.12},loop=True)

def initial_profile(chooser, names):
    if not ROSTER: return None
    lobby=chooser.lobby; used={getattr(ch,'_profilename','') for ch in lobby.get_choosers()}
    # A late joiner may arrive after the initial chooser nodes have gone away.
    used.update(p.getname(full=True) for p in bs.getsession().sessionplayers if p is not chooser.sessionplayer and p.in_game)
    return next((names.index(n) for n in ROSTER if n in names and n not in used),None)

def configure(mode):
    global INITIALIZED,LIMIT,SHUFFLE
    if INITIALIZED:return LIMIT
    c=bs.app.classic; cfg=bs.app.config
    raw=Path('/config/party.json').read_bytes();
    if len(raw)>48000:raise ValueError('oversized party configuration')
    p=json.loads(raw);LIMIT=1 if mode=='campaign' else number(p['limit'],1,8)
    packs=p['content']; profiles={}; from bascenev1lib.actor.spazappearance import Appearance,get_appearances
    if 'Spaz' not in get_appearances(purchases=frozenset()):raise ValueError('standard appearance unavailable')
    std=c.spaz_appearances['Spaz']; allowed={'Spaz'}
    for row in packs['skins'][:32]:
        if not named(row['name']) or row['motif'] not in ('plain','ring','halo','pulse'):raise ValueError('invalid skin')
        k='Skin / '+row['name']; a=Appearance(k);a.character=onyxstudio.painted(row,std) if "paint" in row else std.character;a.icon_texture=std.icon_texture;a.icon_mask_texture=std.icon_mask_texture
        a.default_color=rgb(row['color']);a.default_highlight=rgb(row['accent']);SKINS[k]=row;allowed.add(k)
    for row in packs['maps'][:24]:
        if not named(row['name']):raise ValueError('invalid arena name')
        add_map(row)
    onyxstudio.commit()
    global MISSION
    MISSION=p.get('mission','story')
    for row in p['roster'][:LIMIT]:
        nm=row['name']; char=row['skin'];
        if not named(nm) or char not in allowed or nm in profiles:raise ValueError('invalid player profile')
        profiles[nm]={'character':char,'color':rgb(row['color']),'highlight':rgb(row['accent']),'global':False};ROSTER.append(nm)
    cfg['Player Profiles']=profiles;cfg['Default Player Profiles']={};cfg['Show Tutorial']=False
    cfg['Team Game Max Players']=LIMIT;cfg['Free-for-All Max Players']=LIMIT
    if mode in ('ffa','teams'):
        session=bs.DualTeamSession if mode=='teams' else bs.FreeForAllSession
        classes={k:getattr(importlib.import_module('bascenev1lib.game.'+v[0]),v[1]) for k,v in GAMES.items()};classes['Beacon Dash']=BeaconDash
        locked=c.store.get_unowned_game_types(); blocked=c.store.get_unowned_maps()
        for i,row in enumerate(packs['games'][:24]):
            if not named(row['name']) or row['base'] not in classes or ' / ' in row['base']: raise ValueError('invalid minigame')
            root=classes[row['base']];
            if root in locked: raise ValueError('unavailable rules')
            key='Rules / '+row['name']; attr=f'PartyRule{i}'; cls=type(attr,(root,),{'name':row['name'],'__module__':__name__});globals()[attr]=cls;classes[key]=cls
            opts={'Time Limit':number(row['seconds'],15,300),'Epic Mode':row['epic'] is True};
            if root is BeaconDash: opts['Beacons']=number(row['target'],1,15)
            RULES[key]=opts
        available=(STOCK_MAPS|{('Tiles / ' if 'tiles' in m else 'Remix / ')+m['name'] for m in packs['maps'][:24]})-set(blocked)
        for row in p['rounds'][:24]:
            k=row['game'];cls=classes.get(k); arena=row['map']
            if cls is None or cls in locked or arena not in available or not cls.supports_session_type(session) or arena not in cls.get_supported_maps(session):raise ValueError('incompatible or unavailable round')
            opts=dict(RULES.get(k,{}));opts['map']=arena
            if row.get('seconds'):opts['Time Limit']=number(row['seconds'],15,300)
            if row.get('epic'):opts['Epic Mode']=True
            ROUNDS.append({'type':cls.__module__+'.'+cls.__name__,'settings':opts})
        if not ROUNDS: raise ValueError('empty party playlist')
        cfg[session._playlists_var]={'Party Night':ROUNDS};cfg[session._playlist_selection_var]='Party Night';cfg[session._playlist_randomize_var]=p['shuffle'] is True
    INITIALIZED=True;print('Party mode selected: '+mode,flush=True);return LIMIT

MISSION = 'story'
def cooperative_mission():
    classic=bs.app.classic
    choices={'tower':'Challenges:Runaround','stadium':'Challenges:Football'}
    if MISSION=='story':return 'Easy:'+classic.getcampaign('Easy').get_selected_level()
    match=choices.get(MISSION)
    if not match or not classic.is_game_unlocked(match):raise ValueError('Unavailable co-op event')
    return match

# Both editors use the same native key-symbol policy, mounted by the host launcher.
# Keep it out of party.json: roster/Workshop imports must never change a device's keys.
def keyboard_policy():
    return json.loads(Path('/config/keyboard-policy.json').read_text(encoding='utf8'))


def keyboard_problem(device, draft):
    """Validate before replacing any part of either native device's configuration."""
    policy = keyboard_policy()
    keyboards = bs.app.config.get('Controllers', {}).get('Keyboard', {})
    used = {}
    for seat, defaults in policy['defaults'].items():
        values = draft if seat == device else keyboards.get(seat, {})
        for field, default in defaults.items():
            value = values.get(field, default)
            name = 'Player ' + seat[1:] + ' · ' + policy['actions'][field]
            if value not in policy['allowed'][seat]:
                return name + ': choose a letter, top-row number, arrow or Space.'
            if value in used:
                return name + ' and ' + used[value] + ' use the same key. Choose a free key.'
            used[value] = name
    return None


def keyboard_committed():
    """Native Save is normally debounced; a browser tab can disappear immediately."""
    bs.app.config.commit_if_dirty()
    print('Party keyboard committed', flush=True)
