//! The sights of the Fennek sit on the roof and on the mast. The game lets the camera fly there from the head of the operator,
//! straight through the roof, which looks as if the soldier climbs out. On the Fennek the picture switches at once.
modded class SCR_CharacterCameraHandlerComponent
{
	//------------------------------------------------------------------------------------------------
	override float GetCameraTransitionTime(int pFrom, int pTo)
	{
		if ((pFrom == CharacterCameraSet.CHARACTERCAMERA_ADS_VEHICLE || pTo == CharacterCameraSet.CHARACTERCAMERA_ADS_VEHICLE) && Andx_IsInFennek())
			return 0;

		return super.GetCameraTransitionTime(pFrom, pTo);
	}

	//------------------------------------------------------------------------------------------------
	protected bool Andx_IsInFennek()
	{
		if (!m_OwnerCharacter)
			return false;

		CompartmentAccessComponent access = m_OwnerCharacter.GetCompartmentAccessComponent();
		if (!access || !access.GetCompartment())
			return false;

		return access.GetCompartment().GetOwner().GetRootParent().FindComponent(Andx_FennekMarkingsComponent) != null;
	}
}
