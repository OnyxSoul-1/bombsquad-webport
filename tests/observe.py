# PORT BY ONYX$OUL-1. Test runner only. No mutation of scene, scores, players or inputs.
import babase, bascenev1 as bs, json

def tick():
    a=bs.get_foreground_host_activity()
    if not a:return
    with a.context:
        sess=a.session; rows=[]
        for p in a.players:
            node=p.actor.node if p.actor and getattr(p.actor,'node',None) else None
            rows.append(dict(name=p.getname(full=True),device=p.sessionplayer.inputdevice.name+' '+p.sessionplayer.inputdevice.unique_identifier,skin=p.character,actor=type(p.actor).__name__ if node else None,pos=[round(v,2) for v in node.position] if node else None,lr=round(node.move_left_right,2) if node else 0,ud=round(node.move_up_down,2) if node else 0,bomb=bool(node and node.hold_node and node.hold_node.getnodetype()=='bomb'),bp=bool(node and node.bomb_pressed),color=[round(v,2) for v in node.color] if node else None))
        game=isinstance(a,bs.GameActivity); mp=a.map if game and a.has_begun() else None;doc=dict(a=type(a).__name__,game=getattr(type(a),'name',None),sess=type(sess).__name__,roster=len(sess.sessionplayers),joined=[p.inputdevice.name for p in sess.sessionplayers],cap=sess.max_players,players=rows,map=mp.name if mp else None,crates=len(getattr(mp,'party_crates',[])),time=round(bs.time(),2),next=getattr(sess,'_next_game_spec',{}).get('settings',{}).get('map'),scores=[getattr(t,'points',None) for t in a.teams] if game else [],spots=len(getattr(a,'_spots',[])),target=getattr(a,'_goal',None),beacon=getattr(a,'_spots',[])[getattr(a,'_spot',0)] if getattr(a,'_spots',[]) else None)
        print('PARTYQA '+json.dumps(doc,separators=(',',':')),flush=True)
with babase.ContextRef.empty(): babase.app._party_test_clock=babase.AppTimer(.20,tick,repeat=True)
