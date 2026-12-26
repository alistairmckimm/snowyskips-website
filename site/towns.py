ZONES = {
 'cooma': dict(name='Cooma', towns=['Cooma','Polo Flat'], prices=('$330','$550','$774'), hot=('$330 (min.)','$495','$697'),
               note='Cooma is our cheapest area — it\'s closest to the Cooma landfill.'),
 'z1': dict(name='Zone 1', towns=['Berridale','Jindabyne','East Jindabyne','Tyrolean Village','Kalkite','Dalgety'], prices=('$440','$660','$884'), hot=('$396','$594','$796'),
               note='Our home patch — we\'re based in Berridale, so these towns get quick deliveries and pickups.'),
 'z2': dict(name='Zone 2', towns=['Crackenback','Moonbah','Numeralla','Nimmitabel','Bredbo','Adaminaby','Anglers Reach','Eucumbene','Bungarby'], prices=('$550','$770','$994'), hot=('$495','$693','$895'),
               note='We run bins out here every week — ask if a truck is already in your area for a sharper price.'),
 'z3': dict(name='Zone 3', towns=['Bombala','Delegate','Bibbenluke','Cathcart','Michelago','Yaouk'], prices=('$660','$880','$1,104'), hot=('$594','$792','$994'),
               note='Further out, but still our patch — give us a call and we\'ll plan deliveries around runs already heading your way.'),
 'alpine': dict(name='Alpine resorts', towns=['Thredbo','Perisher','Smiggin Holes','Guthega','Charlotte Pass','Mount Selwyn'], prices=None, hot=None,
               note='Access can be difficult in some of these areas, so it\'s best to give us a call and walk us through your project\'s access and any special requirements.'),
 'quote': dict(name='Outer areas', towns=['Khancoban','Cabramurra','Kiandra','Countegany','Corryong','Walwa','Cudgewa','Tintaldra','Towong','Bendoc','Cann River'], prices=None, hot=None,
               note='Right out to Khancoban, Corryong, Walwa, Cabramurra, Bendoc and Cann River — call us for a price and we\'ll work out the best way to get a bin to you.'),
}
STATE = {'Cann River':'VIC','Corryong':'VIC','Walwa':'VIC','Cudgewa':'VIC','Tintaldra':'VIC','Towong':'VIC','Bendoc':'VIC'}
def slug(t): return t.lower().replace(' ','-')
ALL = [(t,k) for k,z in ZONES.items() for t in z['towns']]

# Smaller localities (26 Dec 2026, from the Localities tab of the pricing Sheet). They get no town page of their own:
# they're used by the /book/ town list (and the price finder) and the site's areaServed list.
LOCALITIES = {
 'cooma': ['Binjura', 'Coonerang', 'Dairymans Plains', 'Dangelong', 'Middle Flat', 'Pine Valley', 'Rock Flat', 'The Brothers'],
 'z1': ['Arable', 'Avonside', 'Beloka', 'Billilingra', 'Bobundara', 'Buckenderra', 'Bunyan', 'Carlaminda', 'Chakola', 'Coolringdon', 'Cootralantra', 'Dry Plain', 'Frying Pan', 'Glen Fergus', 'Hill Top', 'Middlingbank', 'Murrumbucca', 'Myalla', 'Rhine Falls', 'Rocky Plain', 'Rose Valley', 'Shannons Flat', 'Springfield', 'Wambrook'],
 'z2': ['Ando', 'Badja', 'Bocci', 'Boco', 'Bolaro', 'Braemar Bay', 'Bullocks Flat', 'Bumbalong', 'Colinton', 'Glen Allen', 'Greenlands', 'Grosses Plain', 'Gunningrah', 'Holts Flat', 'Ingebirah', 'Ironmungy', 'Jerangle', 'Jimenbuen', 'Jincumbilly', 'Kybeyan', 'Maffra', 'Mount Cooper', 'Nimmo', 'Numbla Vale', 'Old Adaminaby', 'Paupong', 'Peak View', 'Snowy Plain', 'Steeple Flat', 'Tuross', 'Winifred'],
 'z3': ['Bukalong', 'Burra', 'Cambalong', 'Coolumbooka', 'Corrowong', 'Craigie', 'Creewah', 'Lords Hill', 'Merriangaah', 'Mila', 'Mount Darragh', 'Paddys Flat', 'Palarang', 'Providence Portal', 'Quidong', 'Rockton', 'Rosemeath', 'Tombong'],
 'alpine': ['Sawpit Creek', 'Wilsons Valley'],
 'quote': ['Bellbird Creek', 'Bemm River', 'Bonang', 'Bondi Forest', 'Brodribb River', 'Broken Dam', 'Buldah', 'Cabanandra', 'Cabbage Tree Creek', 'Cape Conran', 'Chandlers Creek', 'Club Terrace', 'Combienbar', 'Corringle', 'Delegate River', 'Dellicknora', 'Errinundra', 'Genoa', 'Gipsy Point', 'Gooandra', 'Goongerah', 'Gungarlin', 'Haydens Bog', 'Jarrahmond', 'Lochend', 'Mallacoota', 'Manorina', 'Maramingo Creek', 'Marlo', 'Noorinbee', 'Noorinbee North', 'Nungar', 'Nungatta', 'Nurran', 'Orbost', 'Tamboon', 'Tantangara', 'Tolbar', 'Tonghi Creek', 'Tubbut', 'Wallagaraugh', 'Wangarabell', 'Weeragua', 'Williamsdale', 'Wingan River', 'Wroxham'],
}
LOC_STATE = {'Williamsdale': 'ACT', 'Haydens Bog': 'VIC', 'Delegate River': 'VIC', 'Chandlers Creek': 'VIC', 'Cabanandra': 'VIC', 'Dellicknora': 'VIC', 'Noorinbee North': 'VIC', 'Buldah': 'VIC', 'Tubbut': 'VIC', 'Bonang': 'VIC', 'Noorinbee': 'VIC', 'Weeragua': 'VIC', 'Wroxham': 'VIC', 'Tonghi Creek': 'VIC', 'Goongerah': 'VIC', 'Nurran': 'VIC', 'Wallagaraugh': 'VIC', 'Wingan River': 'VIC', 'Club Terrace': 'VIC', 'Errinundra': 'VIC', 'Maramingo Creek': 'VIC', 'Genoa': 'VIC', 'Bellbird Creek': 'VIC', 'Manorina': 'VIC', 'Tamboon': 'VIC', 'Gipsy Point': 'VIC', 'Cabbage Tree Creek': 'VIC', 'Mallacoota': 'VIC', 'Wangarabell': 'VIC', 'Combienbar': 'VIC', 'Cape Conran': 'VIC', 'Bemm River': 'VIC', 'Orbost': 'VIC', 'Marlo': 'VIC', 'Brodribb River': 'VIC', 'Jarrahmond': 'VIC', 'Lochend': 'VIC', 'Corringle': 'VIC'}
PLACES = sorted([(t,k) for k,z in ZONES.items() for t in z['towns']] + [(t,k) for k,v in LOCALITIES.items() for t in v])
def state_of(t): return STATE.get(t) or LOC_STATE.get(t, 'NSW')
