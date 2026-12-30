"""Rebuild site details from the immutable TD revision. Works one campus at a time."""
from sitekit import *
import site_sports,importlib
def build(c):
 site=Site(c)
 site_sports.build(site)
 # The observed passes consume the surveyed buildings and landscaped ground.
 refinements={'xy':['observed_lotus','observed_north','observed_halls','observed_annex','observed_athletics','observed_newnorth','observed_institutes','observed_art','observed_middle','observed_cottages','observed_history','observed_library','observed_air','observed_quads','observed_planting','observed_waterhall','observed_village','match_main','match_lane','exterior_xy','exterior_xy2','field_axis','field_main','field_gate','field_venue','field_venue2','field_hall','court_link','court_academic','court_halls','court_garden','court_life','court_life2','court_life3','walk_arts','walk_institutes','walk_vision','walk_park','walk_life','walk_life2','walk_life3','walk_life4','ground_pavilion','ground_venue','ground_volley','ground_feng','ground_pod','ground_court_art','ground_life','ground_life2','ground_life3','ground_life4','sight_bridge','sight_spring','sight_islet','sight_shore','sight_weishi','sight_hill','sight_depot','sight_fan','sight_cafe','sight_tea','sight_office','sight_portico','sight_square','sight_life','sight_life2','sight_life3','sight_life4','sight_life5','sight_life6','sight_life7','sight_life8'],
              'sh':['observed_school','observed_park','observed_labs','observed_motto','observed_guoshi','observed_court','observed_exhibits','observed_west','observed_term','observed_arena','observed_gates','observed_ramps','observed_crossings','match_mirror','exterior_sh','match_workshops','exterior_sh2','field_sh','field_sh2','field_sh3','court_sh','court_sh2','court_sh3','court_sh4','walk_sh','walk_sh2','walk_sh3','walk_sh4','ground_sh','ground_sh2','ground_sh3','ground_sh4','ground_sh5','sight_sh','sight_sh2','sight_sh3','sight_sh4','sight_sh5','sight_sh6','sight_sh7','sight_sh8'],
              'hz':['observed_gardens','observed_south','observed_dorm','observed_dormlinks','observed_faculty','observed_residences','observed_forum','observed_northyard','observed_planting','observed_studyhall','exterior_hz','exterior_hz2','exterior_hz3','match_canopy','field_hz','field_hz2','field_hz3','court_hz','court_hz2','court_hz3','court_hz4','walk_hz','walk_hz2','walk_hz3','walk_hz4','ground_hz','ground_hz2','ground_hz3','ground_hz4','ground_hz5','sight_hz','sight_hz2','sight_hz3','sight_hz4','sight_hz5','sight_hz6','sight_hz7']}
 for name in ['site_landscape','site_courts','site_southwest','site_workshop_edges','site_residence','site_dining','entry_'+site.short,'refine_'+site.short,'second_'+site.short,'final_'+site.short,'extra_'+site.short,'site_waterfront','site_bridges','site_gates','site_mobility','closing_'+site.short,'site_north_lane','site_entrance_paths','site_academic','site_siyuan','observed_'+site.short,*refinements[site.short],'court_markings']:
  if (ROOT/'tools'/(name+'.py')).exists():
   g=site.static if name.startswith('entry_') else site
   entries=importlib.import_module(name).build(g)
   if entries:site.entries.extend(entries)
 clear_trees(site)
 if site.key=='shahe':
  import shahe_west_road,shahe_east
  shahe_west_road.build(site)
  shahe_east.build(site)
 import observed_verges,lamp_clearance
 observed_verges.build(site)
 lamp_clearance.build(site)
 from sight_faces import retire
 retire(site)
 return site.finish()
if __name__=='__main__':
 for c in sys.argv[1:] or KEYS:build(c)
