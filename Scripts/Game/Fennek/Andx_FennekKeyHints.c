//! Key hints for the sights of the Fennek. The game only shows the zoom keys for weapons in the hands, and none of the keys for range and laser.
class Andx_FennekKeyHint : SCR_AvailableActionContext
{
	//------------------------------------------------------------------------------------------------
	//! \param action name of the input action, the list shows the key the player has set for it
	//! \param name text or its key in the string table of the game
	void Andx_FennekKeyHint(string action, string name)
	{
		m_sAction = action;
		m_sName = name;
	}

	//------------------------------------------------------------------------------------------------
	override bool IsAvailable(notnull SCR_AvailableActionsConditionData data, float timeSlice)
	{
		Andx_FennekSightComponent sight = Andx_FennekSightComponent.GetOpen();
		return sight && IsNeeded(sight);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsNeeded(notnull Andx_FennekSightComponent sight)
	{
		return true;
	}
}

class Andx_FennekRangeHint : Andx_FennekKeyHint
{
	//------------------------------------------------------------------------------------------------
	protected override bool IsNeeded(notnull Andx_FennekSightComponent sight)
	{
		return !sight.IsObserver();
	}
}

class Andx_FennekLaserHint : Andx_FennekKeyHint
{
	//------------------------------------------------------------------------------------------------
	protected override bool IsNeeded(notnull Andx_FennekSightComponent sight)
	{
		return sight.HasLaser();
	}
}

//! The game shows this one to the gunner itself
class Andx_FennekCameraHint : Andx_FennekKeyHint
{
	//------------------------------------------------------------------------------------------------
	protected override bool IsNeeded(notnull Andx_FennekSightComponent sight)
	{
		return sight.IsObserver();
	}
}

modded class SCR_AvailableActionsDisplay
{
	protected bool m_bAndx_FennekHints;

	//------------------------------------------------------------------------------------------------
	override event void DisplayUpdate(IEntity owner, float timeSlice)
	{
		if (!m_bAndx_FennekHints && m_aActions)
		{
			m_bAndx_FennekHints = true;
			m_aActions.Insert(new Andx_FennekKeyHint("WeaponOpticsZoomIn", "#AR-Keybind_ZoomIn"));
			m_aActions.Insert(new Andx_FennekKeyHint("WeaponOpticsZoomOut", "#AR-Keybind_ZoomOut"));
			m_aActions.Insert(new Andx_FennekRangeHint("WeaponZeroing", "#AR-ControlsHint_AdjustZeroing"));
			m_aActions.Insert(new Andx_FennekLaserHint("WeaponToggleSightsIllumination", "Measure distance"));
			m_aActions.Insert(new Andx_FennekCameraHint("WeaponSwitchOptics", "#AR-Keybind_WeaponSwitchOptics"));
		}

		super.DisplayUpdate(owner, timeSlice);
	}
}
