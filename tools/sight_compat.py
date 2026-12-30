"""Compare current records to the archived records without changing hashes.

Two saved selections for the main portico at L106 now point to the correct
side. The visible label changed but the old URL token is still accepted.
"""
PRESETS={
    'xy3office':(['办公楼中轴',[143,10.87,-106.83],[143,5.95,-141.22]],
                 ['办公楼中轴',[143.,10.87,-91.17],[143.,5.95,-56.78]]),
    'refine-xy-office-north':(['办公楼北门廊',[143,5.62,-109.607],[142.68,3.71,-130.236]],
                              ['办公楼南门廊',[143,5.62,-88.393],[143.32,3.71,-67.764]])
}
def original_view(bid,view):
    code=(view[3]or{}).get('code','') if len(view)>3 else ''
    if bid!='L106' or code not in PRESETS:return view
    before,now=PRESETS[code]
    assert view[:3]==now and view[2][2]>view[1][2]>-92
    return before+view[3:]

def original_link(key,link):
    if key!='L106' or link[1]!='refine-xy-office-north':return link
    assert link==['看正门',link[1],'办公楼南门廊']
    return ['看北门',link[1],'办公楼北门廊']
