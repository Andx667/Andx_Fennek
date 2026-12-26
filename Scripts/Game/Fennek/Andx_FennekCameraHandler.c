//! The sights of the Fennek sit on the roof and on the mast. The game lets the camera fly there from the head of the operator,
//! straight through the roof, which looks as if the soldier climbs out. On the Fennek the picture switches at once.
//! The game also leaves a turret's sight while the key for free look is held. That is Alt, the same key as for the zoom, so on the Fennek the sight stays open.
modded class SCR_CharacterCameraHandlerComponent
{
	protected bool m_bAndx_FreeLook; // forced by this class

	//------------------------------------------------------------------------------------------------
	override void OnBeforeCameraUpdate(float pDt, bool pIsKeyframe)
	{
		Andx_UpdateFreeLook();
		super.OnBeforeCameraUpdate(pDt, pIsKeyframe);
	}

	//------------------------------------------------------------------------------------------------
	//! Free look takes the mouse away from the turret. The game ends it in the sights of a gunner, but not for a passenger with a connected turret, which is what the
	//! commander is. The prefab therefore leaves free look off for that seat, and it is switched on here while the commander looks around the cabin
	protected void Andx_UpdateFreeLook()
	{
		bool sight = Andx_IsInFennekSight();
		bool wanted = !sight && Andx_IsCommander();
		if (wanted != m_bAndx_FreeLook)
		{
			m_bAndx_FreeLook = wanted;
			m_ControllerComponent.SetForcedFreeLook(wanted);
		}

		if (sight && m_ControllerComponent.GetFreeLookInput())
			m_ControllerComponent.SetFreeLook(false, true, true);
	}

	//------------------------------------------------------------------------------------------------
	override int CameraSelector()
	{
		int camera = super.CameraSelector();
		if ((camera == CharacterCameraSet.CHARACTERCAMERA_1ST_VEHICLE || camera == CharacterCameraSet.CHARACTERCAMERA_1ST_TURRET || camera == CharacterCameraSet.CHARACTERCAMERA_3RD_TURRET) && Andx_IsInFennekSight())
			return CharacterCameraSet.CHARACTERCAMERA_ADS_VEHICLE;

		return camera;
	}

	//------------------------------------------------------------------------------------------------
	protected bool Andx_IsInFennekSight()
	{
		bool sight;
		return Andx_IsInFennek() && CheckIsInTurret(sight) && sight;
	}

	//------------------------------------------------------------------------------------------------
	//! Is this the passenger seat without free look of its own? The other ones do not need this class
	protected bool Andx_IsCommander()
	{
		if (!Andx_IsInFennek())
			return false;

		CargoCompartmentSlot seat = CargoCompartmentSlot.Cast(m_OwnerCharacter.GetCompartmentAccessComponent().GetCompartment());
		return seat && !seat.GetForceFreeLook();
	}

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
