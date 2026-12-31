class Andx_FennekLightsAction : SCR_LightsPresenceUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_FennekHighBeamAction : SCR_LightsHiBeamsUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_FennekHazardAction : SCR_LightsHazardUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_CoreVehicle.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}
