// Written by tools/build_addon.py
//! Material of every character and symbol on the vehicle's signs
class Andx_FennekSignTable
{
	protected static ref map<string, ResourceName> s_mMaterials;

	//------------------------------------------------------------------------------------------------
	static ResourceName Get(string key)
	{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}

	//------------------------------------------------------------------------------------------------
	protected static void Fill()
	{
		s_mMaterials = new map<string, ResourceName>();
		s_mMaterials.Insert("Echelon_Battalion", "{57EF2D2D01477FCC}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Battalion.emat");
		s_mMaterials.Insert("Echelon_Company", "{906E0ECECDC41CF2}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Company.emat");
		s_mMaterials.Insert("Echelon_None", "{6F6DF79D4F063B6C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_None.emat");
		s_mMaterials.Insert("Echelon_Platoon", "{2E9E04D27260E05B}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Platoon.emat");
		s_mMaterials.Insert("Echelon_Regiment", "{1D222DA9AB75DB41}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Regiment.emat");
		s_mMaterials.Insert("Echelon_Section", "{E993806777D3ABF8}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Section.emat");
		s_mMaterials.Insert("Echelon_Squad", "{D4C7B995C7A41161}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Squad.emat");
		s_mMaterials.Insert("Plate_0", "{7A6EE288992DCBC1}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_0.emat");
		s_mMaterials.Insert("Plate_1", "{13E5F81A3B65BFAF}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_1.emat");
		s_mMaterials.Insert("Plate_2", "{6EBC91E1CB010F24}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_2.emat");
		s_mMaterials.Insert("Plate_3", "{4FD44BE3558D03E0}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_3.emat");
		s_mMaterials.Insert("Plate_4", "{9539DCA869303BD6}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_4.emat");
		s_mMaterials.Insert("Plate_5", "{E904A27CCFBD906E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_5.emat");
		s_mMaterials.Insert("Plate_6", "{EDC8CC5994ECA894}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_6.emat");
		s_mMaterials.Insert("Plate_7", "{ABA08E3D2A03B864}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_7.emat");
		s_mMaterials.Insert("Plate_8", "{10AAA4ACF4FE03B8}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_8.emat");
		s_mMaterials.Insert("Plate_9", "{2AFB6B1F441F1817}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_9.emat");
		s_mMaterials.Insert("Plate_Blank", "{E071EBD6B0870398}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Plate_Blank.emat");
		s_mMaterials.Insert("Sign_0", "{92ADD17C41633CDE}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_0.emat");
		s_mMaterials.Insert("Sign_1", "{06474ABC9C3E1CE9}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_1.emat");
		s_mMaterials.Insert("Sign_2", "{DB4A45D63D1489FB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_2.emat");
		s_mMaterials.Insert("Sign_3", "{504DEE18D2A62D14}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_3.emat");
		s_mMaterials.Insert("Sign_4", "{28F92F605779307F}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_4.emat");
		s_mMaterials.Insert("Sign_5", "{736CE71528532FEB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_5.emat");
		s_mMaterials.Insert("Sign_6", "{FCA207E7B0E215F6}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_6.emat");
		s_mMaterials.Insert("Sign_7", "{73E4C6A0E657C8D8}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_7.emat");
		s_mMaterials.Insert("Sign_8", "{7E1D95418D68D6B3}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_8.emat");
		s_mMaterials.Insert("Sign_9", "{84AC018A7A0084D5}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_9.emat");
		s_mMaterials.Insert("Sign_A", "{93863E1314D1DA06}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_A.emat");
		s_mMaterials.Insert("Sign_B", "{43342E5D3211FA4F}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_B.emat");
		s_mMaterials.Insert("Sign_Blank", "{857D4323497A21A1}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Blank.emat");
		s_mMaterials.Insert("Sign_C", "{0A92498EFAF1A35C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_C.emat");
		s_mMaterials.Insert("Sign_D", "{0F58845C88A81BE9}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_D.emat");
		s_mMaterials.Insert("Sign_E", "{2DF428CECBE8737E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_E.emat");
		s_mMaterials.Insert("Sign_F", "{B82AA491D6715C83}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_F.emat");
		s_mMaterials.Insert("Sign_G", "{FFE13E7F29D40BA0}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_G.emat");
		s_mMaterials.Insert("Sign_H", "{4741103E88FD5408}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_H.emat");
		s_mMaterials.Insert("Sign_I", "{1F3DCF22F3B3522C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_I.emat");
		s_mMaterials.Insert("Sign_J", "{C62579F30E992D1E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_J.emat");
		s_mMaterials.Insert("Sign_K", "{871B46AF6A520894}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_K.emat");
		s_mMaterials.Insert("Sign_L", "{719EBD4FC8F56C41}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_L.emat");
		s_mMaterials.Insert("Sign_M", "{818BC4497010126D}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_M.emat");
		s_mMaterials.Insert("Sign_N", "{C86A0676363FE17C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_N.emat");
		s_mMaterials.Insert("Sign_O", "{14C5447F71778B6A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_O.emat");
		s_mMaterials.Insert("Sign_P", "{3744C6DE8D537858}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_P.emat");
		s_mMaterials.Insert("Sign_Q", "{3D5BDFD33A8CC784}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Q.emat");
		s_mMaterials.Insert("Sign_R", "{018EE44A58D921EB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_R.emat");
		s_mMaterials.Insert("Sign_S", "{F812B4541505657D}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_S.emat");
		s_mMaterials.Insert("Sign_T", "{68DAE6FCFAAAE3B0}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_T.emat");
		s_mMaterials.Insert("Sign_U", "{6288CB328B38BEC6}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_U.emat");
		s_mMaterials.Insert("Sign_V", "{89AA07DE177940BF}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_V.emat");
		s_mMaterials.Insert("Sign_W", "{2787756A693DCB82}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_W.emat");
		s_mMaterials.Insert("Sign_X", "{D95FDCD9C5AB11C2}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_X.emat");
		s_mMaterials.Insert("Sign_Y", "{B28542133ADF1466}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Y.emat");
		s_mMaterials.Insert("Sign_Z", "{638AEC8A86997283}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Z.emat");
		s_mMaterials.Insert("Symbol_AirDefence", "{7A53E93EA0FD76B0}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_AirDefence.emat");
		s_mMaterials.Insert("Symbol_Armour", "{3F5E3F1D126E7C17}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Armour.emat");
		s_mMaterials.Insert("Symbol_ArmouredRecon", "{A7E1CE5FB1B536F6}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_ArmouredRecon.emat");
		s_mMaterials.Insert("Symbol_Artillery", "{97FAA6723451D51D}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Artillery.emat");
		s_mMaterials.Insert("Symbol_Engineers", "{144412E3AD6CCA73}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Engineers.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras", "{FD636F4825DF486F}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_FDGOUltras.emat");
		s_mMaterials.Insert("Symbol_Frame", "{25242B04A1537FAF}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Frame.emat");
		s_mMaterials.Insert("Symbol_Headquarters", "{46E776C37D933F1D}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Headquarters.emat");
		s_mMaterials.Insert("Symbol_Infantry", "{E93B35D1C4A64BC3}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Infantry.emat");
		s_mMaterials.Insert("Symbol_MechInfantry", "{044BE4B46CF02CFA}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_MechInfantry.emat");
		s_mMaterials.Insert("Symbol_Medical", "{B7CEDC6C3F184FD6}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Medical.emat");
		s_mMaterials.Insert("Symbol_None", "{C385577E6237C251}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_None.emat");
		s_mMaterials.Insert("Symbol_Recon", "{52363AB0DFE61039}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Recon.emat");
		s_mMaterials.Insert("Symbol_Signals", "{70E3E3D03DC141F8}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Signals.emat");
		s_mMaterials.Insert("Symbol_Supply", "{6620187725BBCB9E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Supply.emat");
		s_mMaterials.Insert("Echelon_Battalion_Dark", "{007F4345A7E898D5}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Battalion_Dark.emat");
		s_mMaterials.Insert("Echelon_Company_Dark", "{BE74D32C4B091E0C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Company_Dark.emat");
		s_mMaterials.Insert("Echelon_Platoon_Dark", "{053966AB895DC2AB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Platoon_Dark.emat");
		s_mMaterials.Insert("Echelon_Regiment_Dark", "{FBEC847D22B0B65A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Regiment_Dark.emat");
		s_mMaterials.Insert("Echelon_Section_Dark", "{C457524DC4006109}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Section_Dark.emat");
		s_mMaterials.Insert("Echelon_Squad_Dark", "{98231FF8341FCE5F}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Echelon_Squad_Dark.emat");
		s_mMaterials.Insert("Sign_0_Dark", "{AB43A8F44E8CB866}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Sign_1_Dark", "{C8842F4FDD2B442E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Sign_2_Dark", "{6F498D6C10B30D60}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Sign_3_Dark", "{A42169BD0EED2E01}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Sign_4_Dark", "{FC11EFE552C23D6A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Sign_5_Dark", "{2D4F898AD631F87A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Sign_6_Dark", "{9AE99E768DFCFBE7}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Sign_7_Dark", "{F7D8D9C1A71E56F7}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Sign_8_Dark", "{80C41C761FA43AC5}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Sign_9_Dark", "{7BB23FC0BCA327D9}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Sign_A_Dark", "{99D08EE3D5DD593A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_A_Dark.emat");
		s_mMaterials.Insert("Sign_B_Dark", "{71F93FB8E1D4D07E}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_B_Dark.emat");
		s_mMaterials.Insert("Sign_C_Dark", "{6641033177EC7544}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_C_Dark.emat");
		s_mMaterials.Insert("Sign_D_Dark", "{58495A53F012164B}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_D_Dark.emat");
		s_mMaterials.Insert("Sign_E_Dark", "{32C218AB683532C0}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_E_Dark.emat");
		s_mMaterials.Insert("Sign_F_Dark", "{238A134119CFB535}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_F_Dark.emat");
		s_mMaterials.Insert("Sign_G_Dark", "{10D83C5E41CCC74A}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_G_Dark.emat");
		s_mMaterials.Insert("Sign_H_Dark", "{CCB8688E1CAE8A54}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_H_Dark.emat");
		s_mMaterials.Insert("Sign_I_Dark", "{9D8BAF7D6F042980}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_I_Dark.emat");
		s_mMaterials.Insert("Sign_J_Dark", "{FCC8B2EB489609EC}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_J_Dark.emat");
		s_mMaterials.Insert("Sign_K_Dark", "{937434F96AFDFAAB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_K_Dark.emat");
		s_mMaterials.Insert("Sign_L_Dark", "{DEE8F544E54A8668}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_L_Dark.emat");
		s_mMaterials.Insert("Sign_M_Dark", "{AEA138391770D7FF}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_M_Dark.emat");
		s_mMaterials.Insert("Sign_N_Dark", "{F8A7DE42583DCE04}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_N_Dark.emat");
		s_mMaterials.Insert("Sign_O_Dark", "{FCCCD837A994EE23}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_O_Dark.emat");
		s_mMaterials.Insert("Sign_P_Dark", "{FB183A1A22F31736}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_P_Dark.emat");
		s_mMaterials.Insert("Sign_Q_Dark", "{E72E6FA0C112E5D3}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Q_Dark.emat");
		s_mMaterials.Insert("Sign_R_Dark", "{682B66803F1F55CA}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_R_Dark.emat");
		s_mMaterials.Insert("Sign_S_Dark", "{9FAA268A8FB29955}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_S_Dark.emat");
		s_mMaterials.Insert("Sign_T_Dark", "{B1E8E61AB44DB1DB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_T_Dark.emat");
		s_mMaterials.Insert("Sign_U_Dark", "{EA384F249292F95B}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_U_Dark.emat");
		s_mMaterials.Insert("Sign_V_Dark", "{B3ACC46E569E89CE}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_V_Dark.emat");
		s_mMaterials.Insert("Sign_W_Dark", "{C03EDB28DA4F73AC}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_W_Dark.emat");
		s_mMaterials.Insert("Sign_X_Dark", "{E731EB7A08C1A939}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_X_Dark.emat");
		s_mMaterials.Insert("Sign_Y_Dark", "{880D4091C02FDD4C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Y_Dark.emat");
		s_mMaterials.Insert("Sign_Z_Dark", "{056685048470E8DC}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Sign_Z_Dark.emat");
		s_mMaterials.Insert("Symbol_AirDefence_Dark", "{CBA62ABA4BF7D332}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_AirDefence_Dark.emat");
		s_mMaterials.Insert("Symbol_Armour_Dark", "{1808E9E7A2858DBD}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Armour_Dark.emat");
		s_mMaterials.Insert("Symbol_ArmouredRecon_Dark", "{814B03B491F65485}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_ArmouredRecon_Dark.emat");
		s_mMaterials.Insert("Symbol_Artillery_Dark", "{E4917E64B7D00E92}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Artillery_Dark.emat");
		s_mMaterials.Insert("Symbol_Engineers_Dark", "{C4E00A4601280406}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Engineers_Dark.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras_Dark", "{06E2ED30016B36F2}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_FDGOUltras_Dark.emat");
		s_mMaterials.Insert("Symbol_Frame_Dark", "{019DF29DA43B7E82}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Frame_Dark.emat");
		s_mMaterials.Insert("Symbol_Headquarters_Dark", "{1CF7AB832997676C}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Headquarters_Dark.emat");
		s_mMaterials.Insert("Symbol_Infantry_Dark", "{D62D65AA3CB11858}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Infantry_Dark.emat");
		s_mMaterials.Insert("Symbol_MechInfantry_Dark", "{A7821644F257B9D1}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_MechInfantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Medical_Dark", "{28D6A0DBB3B94FCB}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Medical_Dark.emat");
		s_mMaterials.Insert("Symbol_Recon_Dark", "{2B75865B1C133456}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Recon_Dark.emat");
		s_mMaterials.Insert("Symbol_Signals_Dark", "{8FCB26A8EA81E976}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Signals_Dark.emat");
		s_mMaterials.Insert("Symbol_Supply_Dark", "{485BE4F12431FDAF}Assets/Vehicles/Wheeled/Fennek/Data/Signs/Symbol_Supply_Dark.emat");
	}
}
