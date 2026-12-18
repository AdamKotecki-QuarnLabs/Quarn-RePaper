import unittest
from matched_s09p import *
import test_s09m
class Tests(unittest.TestCase):
    def test_phase(self):
        self.assertAlmostEqual(phase_error((0,1,'X',70,123),[0,0]),0)
        self.assertAlmostEqual(phase_error((0,1,'X',70,5),[0,0]),5)
    def test_control_preserves_mask(self):
        im=np.zeros((200,97,4),np.uint8);im[:,14:84,3]=255;im[20:40,20:44,1]=99
        a=control_image(im,0.)
        np.testing.assert_array_equal(im[:,:,3],a[:,:,3])
        self.assertTrue(np.all(a[:,20,:3]==a[:,44,:3]))
    def test_ink_empty(self):
        b=test_s09m.S09mTests().make(.35)
        self.assertEqual(contact_ink(b,(0,2,'X',70,10)),3800)
    def test_orientation_mask(self):
        im=np.zeros((200,97,4),np.uint8);im[10:,12:80,3]=255
        a=control_image(im,20.)
        self.assertEqual(a[20,30,1],133);self.assertEqual(a[60,30,1],224)
if __name__=='__main__':unittest.main()
