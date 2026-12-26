//! Switches on the dashboard are for the driver. The game offers them to every seat of the same section, and different sections
//! would stop the crew from changing seats.
class Andx_FennekDriver
{
	//------------------------------------------------------------------------------------------------
	//! \return true if the user sits in the driver's seat of the vehicle that owns the action
	static bool IsDriver(IEntity user, notnull IEntity owner)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || !character.IsInVehicle())
			return false;

		CompartmentAccessComponent access = character.GetCompartmentAccessComponent();
		if (!access)
			return false;

		PilotCompartmentSlot seat = PilotCompartmentSlot.Cast(access.GetCompartment());
		return seat && seat.GetOwner().GetRootParent() == owner.GetRootParent();
	}
}

class Andx_FennekLightsAction : SCR_LightsPresenceUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_FennekDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_FennekHighBeamAction : SCR_LightsHiBeamsUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_FennekDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_FennekHazardAction : SCR_LightsHazardUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_FennekDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}
