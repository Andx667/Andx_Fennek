//! Switches the lamp of the convoy marker at the rear, with a switch on the dashboard. Only the driver can use it.
//! The marker uses the game's search light type, which nothing else on the vehicle needs.
class Andx_FennekConvoyLightAction : ScriptedUserAction
{
	protected BaseLightManagerComponent m_Lights;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Lights = BaseLightManagerComponent.Cast(pOwnerEntity.FindComponent(BaseLightManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Lights && Andx_FennekDriver.IsDriver(user, GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBroadcastScript()
	{
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The server switches the light, the light manager replicates it
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Lights)
			m_Lights.SetLightsState(ELightType.SearchLight, !m_Lights.GetLightsState(ELightType.SearchLight));
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Lights && m_Lights.GetLightsState(ELightType.SearchLight))
			outName = "Switch convoy marker off";
		else
			outName = "Switch convoy marker on";

		return true;
	}
}
