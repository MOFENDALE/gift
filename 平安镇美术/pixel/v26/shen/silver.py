"""银丝从额角往耳后收。眼、鼻、颊、唇的坐标在各自的面稿上，不跟着髻心走。"""

BUN = '''
......55555555
....556677777655
...56678899998765
..5678899876788765
.567898776788977665
.578876667896556765
5678765678865567765
57876657876657877665
57866578765788766765
57765787678876567765
56657876887656778665
.566876776557887665
.556667665678766655
..5566556776555555
....55555555555
'''

PLUM = '''
............qq
...........qeuq..qs
........qrrqdfq.qvq
.......qcufbdrqsvq
.......qbedv!tcuq
ssttuuvvqcdtvdeeq
ttssssrqecdebceq
......qfdqedaqq
.......qqqceq
..........qq
'''

FACE = '''
...........5555555555
........556778888777655
......55788999!!998877655
.....57899!!!9988889998765
....57899998777777888998765
...5789987777889999987777765
..578998788999!!9887766678765
..589987899999988766777778865
.57888999777889998777899877865
.57889876666567889999998876675
.57898766XYYZZ56888887777888665
.578876XYUUUUVZ5777666778998765
.56786YUVVVVVVVUZ67888998877775
.5677ZUVVVWWWVVVUYY578776677665
.5677UVWWWWVVVVVVUZZ57777788665
.567ZVVVVVVVVVVVVVUZZ5667787655
.566UVVVVVVVVWWVVVVUZ5678776655
.56ZVVVVVVVVVVVVVVVUZ5667666655
.56UVVVVVVVVVVVVVVVVZ5666577655
.5YUVVVVVVVVVVVVVVVUZZ56567765
.5YVVVVVVVVVVVVVVVVUZZ56566665
..XVVVVVVVVVVVVVVVVUUZ55XYY565
..YVVVVVVVVVVVVVVVVUUZ5YUUUZ55
..YVVVVVVVVVVVVVVVVUUZ5ZUYUZ55
..YUVVVVVVVVVVVVVVVUUZ5ZYZU56
..YUVVVVVVVVVVVVVVUUUZ5ZYYZ56
..YUVVVVVVVVVVVVVUUUUZYUUZ55
..YUVVVVVVVVVVVVVUUUZZXZZX55
...ZUVVVVVVVVVVVUUUUZYX5555
...YUVVVVVVVVVVUUUUZYYX555
....YUVVVVVVVVUUUUZZYYX55
....YUVVVVVVVUUUZZZYXX55
.....YUVVVVVUUUZZZYX..5
.....XYUVVVUUUZZYYX
......XYUUUUZZZYX
.......XYUUZZYYX
........XYYYXX
.........XXX
'''

# 两组眉眼由瞳高、下睑和挤出的笑纹区别；行首从远眼起。
EYES = {
    'rest': '''
...67......7666
..65......65..667
.7..............78
...ZZ.....ZZZZ
..XIXY...YIIIXXZ
.ZIIL....jILWY..Z
..YY.....YXYZ...Z
...Z......ZZ...Z.Z
............ZZZ
..n.......nnnn''',
    'look': '''
...66......66677
..67......67...67
.7..............7
..YXX....YXXX
.ZIIIY...IIIIIXY
.jWIL....jWILLX.Z
.jIIZ....jIILLX
.ZYY.....YXXYZ..Z
...Z......ZZ..ZZ
..n........nnn''',
    'low': '''
............7666
...76......65...67
..67......7.....7
...Z.......ZZ
..YZZ.....ZZZZ
..XIXY...YIIIIIXY
..jIZ....XjLLXZ.Z
...Z......XXZ..Z.Z
............ZZZ
..n.......nnnn''',
    'smile': '''
...........76667
...67.....66...67
..67.....7
...........ZZ
...ZZ.....YXXX
..YXXY...XIIIXIXY
.ZXY.....XY....ZZ
....Z......ZZ.Z..Z
..n.........ZZ
.nn.......nnnnn''',
}

EYES['blink'] = '''
...67......7666
..65......65..667
.7..............78
...ZZ.....ZZZZ
..ZZ......ZZZZ
.ZYXXY...YXXXXXXY
....Z......ZZ...Z
..............ZZ
..n.......nnnn'''

MOUTH = {
    'rest': '........Z/.YjjjY.Y/..onnn/...W',
    'smile': '........Y/.Yjjjjjj/..noooZ/...WW',
    'part': '...YY...Z/..YIIjY./..YjoY/...n',
    'call': '........Y/.jIIIIjj/..jLLjY/..Yoon/...Zn',
}


def head(p, x=94, y=27, eyes='rest', mouth='rest'):
    p.dots(x + 16, y - 9, BUN)
    p.dots(x, y, FACE)
    p.dots(x + 18, y - 3, PLUM)
    p.dots(x + 2, y + 15, EYES[eyes])
    p.dots(x + 6, y + 21, '...W/..W./..W./.ZW./.ZYZ/...U')
    p.dots(x + 5, y + 28, MOUTH[mouth])
    p.dots(x + 6, y + 26, 'Z......Z/Z.......Z/.........Z')
    p.dots(x + 21, y + 27, '..qv/..tu/..qs/..q/.BE/.GHB/.DGB/..B')
    p.dots(x + 19, y + 22, '...67/..76/..6/..6/.7')
